import pymupdf as fitz
from PIL import Image, ImageChops, ImageFilter, ImageOps
import io
import os
import shutil
import tempfile
import time

# Last-resort compression: rebuild the pages as pictures.
#
# What matters for readability is RESOLUTION, so the search looks for the
# highest resolution whose file still fits the target at a decent JPEG quality,
# then spends the bytes that are left on quality, so the result lands just
# under the target. Pages are kept in memory as compact JPEGs (not raw pixels),
# so long documents do not need a low resolution to save memory.

PAGE_BASE_QUALITY = 93     # in-memory copy of each rendered page
MAX_RENDER_PIXELS = 4_000_000   # per page
MIN_DPI = 30
READABLE_DPI = 60          # below this colour pages are too soft; try other modes
Q_FLOOR = 28               # lowest JPEG quality we accept while looking for dpi
READABLE_SCAN_DPI = 125    # text scans are never made coarser than this
PAGE_OVERHEAD = 700        # rough PDF bytes added per page
FILE_OVERHEAD = 1500

LAST_CHOICE = {}           # what the last run picked (used by tests / logs)


def _remove(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _jpeg(img, quality):
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True, progressive=True)
    return buffer.getvalue()


def _start_dpi(target_kb, pages):
    """How sharply to render. Plain text pages need about 150 dpi to stay crisp
    in black-and-white, so short documents are rendered at 150; very long ones
    are rendered lower to keep the job fast on a small server."""
    if pages <= 12:
        return 150
    if pages <= 25:
        return 120
    if pages <= 60:
        return 96
    return 72


class _Pages:
    """Rendered pages kept as compact JPEGs; pictures are made on demand."""

    def __init__(self, input_pdf, target_kb, max_dpi=None):
        doc = fitz.open(input_pdf)
        try:
            self.count = len(doc)
            self.render_dpi = _start_dpi(target_kb, self.count)
            if max_dpi:
                self.render_dpi = min(self.render_dpi, max_dpi)
            self.items = []          # (jpeg bytes, page_w_pt, page_h_pt, rendered dpi)
            for page in doc:
                rect = page.rect
                dpi = float(self.render_dpi)
                pixels = (rect.width / 72 * dpi) * (rect.height / 72 * dpi)
                if pixels > MAX_RENDER_PIXELS:
                    dpi = max(20.0, dpi * (MAX_RENDER_PIXELS / pixels) ** 0.5)
                pix = page.get_pixmap(dpi=int(dpi), alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=PAGE_BASE_QUALITY, subsampling=0)
                self.items.append((buf.getvalue(), rect.width, rect.height, int(dpi)))
        finally:
            doc.close()
        self.sizes = [(w, h) for _, w, h, _ in self.items]
        self._cache_key = None
        self._cache = None

    def sample_indexes(self, limit=8):
        """Evenly spread page numbers used to estimate sizes quickly."""
        if self.count <= limit:
            return list(range(self.count))
        step = (self.count - 1) / (limit - 1)
        return sorted({int(round(i * step)) for i in range(limit)})

    def pictures(self, dpi, mode, subset=None):
        """Pages at the given dpi (all, or only the listed ones). mode: RGB / L / 1."""
        key = (dpi, mode)
        if subset is None and self._cache_key == key:
            return self._cache
        out = []
        for index, (data, w, h, rendered) in enumerate(self.items):
            if subset is not None and index not in subset:
                continue
            img = Image.open(io.BytesIO(data)).convert("RGB")
            if dpi < rendered:
                f = dpi / rendered
                img = img.resize(
                    (max(1, int(img.width * f)), max(1, int(img.height * f))),
                    Image.LANCZOS,
                )
                # small sharpening after shrinking keeps text edges readable
                img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=2))
            if mode == "L":
                img = img.convert("L")
            elif mode == "1":
                img = _to_bw(img)
            out.append(img)
        if subset is not None:
            return out
        total = sum(p.width * p.height for p in out)
        if total <= 12_000_000:           # cache only when small enough
            self._cache_key, self._cache = key, out
        else:
            self._cache_key = self._cache = None
        return out


def _to_bw(img):
    """Crisp black-and-white. The threshold is relative to the page's own
    background so faint text on dark or light pages is kept."""
    gray = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    hist = gray.histogram()
    bg = max(range(256), key=lambda i: hist[i])          # dominant tone
    far = 0 if bg > 127 else 255
    threshold = int(bg + 0.3 * (far - bg))
    if bg > 127:
        mask = gray.point(lambda p: 255 if p > threshold else 0)
    else:
        mask = gray.point(lambda p: 255 if p > threshold else 0)
    return mask.convert("1")


def _scan_bw(img):
    """Black-and-white for photographed or scanned text. Each dot is compared
    with the paper around it, so shadows and uneven light do not wipe out thin
    letters (including Hindi)."""
    gray = img.convert("L")
    radius = max(4.0, 12.0 * gray.width / 1000.0)
    ink = ImageChops.subtract(gray.filter(ImageFilter.BoxBlur(radius)), gray)
    return ink.point(lambda p: 0 if p > 25 else 255).convert("1")


def _scan_pdf(pages, dpi, path):
    images = [_scan_bw(p) for p in pages.pictures(dpi, "L")]
    return _build_bw_pdf(images, pages.sizes, path)


def _looks_like_text(pages):
    """True when pages are mostly one background tone plus text (documents),
    not photos or rich gradients."""
    flat = total = 0
    for data, _, _, _ in pages.items:
        small = Image.open(io.BytesIO(data)).convert("L").resize((200, 260))
        hist = small.histogram()
        peak = max(range(256), key=lambda i: hist[i])
        near = sum(hist[max(0, peak - 14): peak + 15])
        flat += near
        total += sum(hist)
    return total > 0 and flat / total > 0.55


def _build_jpeg_pdf(jpegs, sizes, path):
    out = fitz.open()
    try:
        for data, (w, h) in zip(jpegs, sizes):
            page = out.new_page(width=w, height=h)
            page.insert_image(page.rect, stream=data)
        out.save(path, garbage=4, deflate=True)
    finally:
        out.close()
    return os.path.getsize(path)


def _build_bw_pdf(images, sizes, path):
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    for im, (w, h) in zip(images, sizes):
        buf = io.BytesIO()
        im.save(buf, format="PDF", resolution=max(1.0, im.width / (w / 72.0)))
        buf.seek(0)
        writer.append(PdfReader(buf))
    with open(path, "wb") as handle:
        writer.write(handle)
    return os.path.getsize(path)


def _tiny_typed(input_pdf, output_pdf, target_kb, temp_path, started):
    """A typed (not scanned) PDF with very little room per page. No picture of
    the pages can be sharp at this size, so do not spend minutes searching:
    render once at low resolution and take the sharpest black-and-white that
    fits. The caller warns the visitor and offers the original-quality file."""
    target = int(target_kb * 1024)
    pages = _Pages(input_pdf, target_kb, max_dpi=72)
    dpis, d = [], float(pages.render_dpi)
    while d >= 8:
        dpis.append(int(round(d)))
        d *= 0.85
    best = None
    lo, hi = 0, len(dpis) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        path = temp_path()
        size = _build_bw_pdf(pages.pictures(dpis[mid], "1"), pages.sizes, path)
        if size <= target:
            _remove(best[0] if best else None)
            best, hi = (path, size, dpis[mid]), mid - 1
        else:
            if best is None and mid == len(dpis) - 1:
                best = (path, size, dpis[mid])      # smallest there is
            else:
                _remove(path)
            lo = mid + 1
    if best is None:
        path = temp_path()
        best = (path, _build_bw_pdf(pages.pictures(dpis[-1], "1"), pages.sizes, path), dpis[-1])
    LAST_CHOICE.clear()
    LAST_CHOICE.update(mode="1", dpi=best[2], too_small=best[2] < 70,
                       seconds=round(time.time() - started, 1))
    shutil.move(best[0], output_pdf)
    return os.path.getsize(output_pdf)


def compress_to_target(input_pdf, output_pdf, target_kb, time_budget=110, extras=None,
                       typed=False):
    started = time.time()
    target = int(target_kb * 1024)
    out_dir = os.path.dirname(os.path.abspath(output_pdf)) or None

    def out_of_time():
        return time.time() - started > time_budget

    def temp_path():
        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False, dir=out_dir)
        tmp.close()
        return tmp.name

    if typed:
        doc = fitz.open(input_pdf)
        try:
            count = len(doc)
        finally:
            doc.close()
        if target_kb / max(1, count) < 20:
            return _tiny_typed(input_pdf, output_pdf, target_kb, temp_path, started)

    pages = _Pages(input_pdf, target_kb)
    overhead = FILE_OVERHEAD + PAGE_OVERHEAD * pages.count
    sizes = pages.sizes

    # dpi steps: about 8 % apart, from the rendered dpi down to MIN_DPI
    dpis = []
    d = float(pages.render_dpi)
    while d >= MIN_DPI:
        dpis.append(int(round(d)))
        d *= 0.92
    dpis = sorted(set(dpis), reverse=True)

    sample = pages.sample_indexes()
    scale_up = pages.count / float(len(sample))

    def est(dpi, mode, q):
        pics = pages.pictures(dpi, mode, subset=set(sample))
        return sum(len(_jpeg(p, q)) for p in pics) * scale_up + overhead

    def est_bw(dpi):
        total = 0
        for p in pages.pictures(dpi, "1", subset=set(sample)):
            b = io.BytesIO()
            p.save(b, format="TIFF", compression="group4")
            total += len(b.getvalue())
        return total * scale_up + overhead

    def best_dpi(fits):
        """Highest dpi for which fits(dpi) is true (size shrinks as dpi falls)."""
        lo, hi, found = 0, len(dpis) - 1, None
        while lo <= hi:
            mid = (lo + hi) // 2
            if fits(dpis[mid]):
                found, hi = dpis[mid], mid - 1
            else:
                lo = mid + 1
            if out_of_time():
                break
        return found

    def finish_jpeg(dpi, mode, floor=Q_FLOOR):
        """Pick the best JPEG quality for this resolution. The real PDF is built,
        its true overhead measured, and the quality retuned, so the file lands
        just under the target without wasting bytes."""
        nonlocal overhead
        pics = pages.pictures(dpi, mode)

        def search(lo, hi):
            pick = None
            while lo <= hi and not out_of_time():
                q = (lo + hi) // 2
                if est(dpi, mode, q) <= target:
                    pick, lo = q, q + 1
                else:
                    hi = q - 1
            return pick

        q = search(floor, 92)
        if q is None:
            q = floor
        best = None
        tried = set()
        for _ in range(6):
            if q in tried or q < 10:
                break
            tried.add(q)
            jpegs = [_jpeg(p, q) for p in pics]
            path = temp_path()
            size = _build_jpeg_pdf(jpegs, sizes, path)
            overhead = max(0, size - sum(len(j) for j in jpegs))   # measured
            if size <= target:
                if best is None or q > best[2]:
                    _remove(best[0] if best else None)
                    best = (path, size, q)
                else:
                    _remove(path)
                if size >= target * 0.94 or q >= 92:
                    break
                higher = search(q + 1, 92)       # room left: spend it on quality
                if higher is None or higher <= q:
                    break
                q = higher
            else:
                _remove(path)
                lower = search(max(10, floor - 18), q - 1)   # over: retune downwards
                q = lower if lower is not None and lower < q else q - 2
        return best

    chosen = None
    info = {}
    text_doc = _looks_like_text(pages)
    info["text_doc"] = text_doc

    # Is the target too small for this text to stay readable? We still give the
    # size that was asked for, but also build readable copies to offer.
    too_small = False
    floor_dpi = min(READABLE_SCAN_DPI, pages.render_dpi)
    if text_doc:
        floor_path = temp_path()
        floor_size = _scan_pdf(pages, floor_dpi, floor_path)
        too_small = floor_size > target
        info["readable_bytes"] = floor_size
        original = os.path.getsize(input_pdf)
        if too_small and extras is not None and floor_size < original * 0.9:
            extras["bw"] = floor_path
            colour_path = temp_path()
            size = _build_jpeg_pdf(
                [_jpeg(p, 22) for p in pages.pictures(pages.render_dpi, "RGB")],
                sizes, colour_path)
            if size < original * 0.9:
                extras["colour"] = colour_path
            else:
                _remove(colour_path)
        else:
            _remove(floor_path)

    rgb_dpi = None if too_small else best_dpi(lambda d: est(d, "RGB", Q_FLOOR) <= target)
    info["rgb_dpi"] = rgb_dpi

    colour_ok = bool(rgb_dpi and rgb_dpi >= (100 if text_doc else READABLE_DPI))

    if too_small:
        colour_ok = False
        # Black-and-white keeps the most detail at a tiny size.
        info["too_small"] = True
        for dpi in [d for d in dpis if d < floor_dpi] + [26, 22, 18, 15, 12, 10]:
            path = temp_path()
            size = _scan_pdf(pages, dpi, path)
            if size <= target:
                chosen = (path, size)
                info.update(mode="1", dpi=dpi)
                break
            _remove(path)

    if colour_ok:
        result = finish_jpeg(rgb_dpi, "RGB")
        if result:
            chosen = result[:2]
            info.update(mode="RGB", dpi=rgb_dpi, q=result[2])
    if chosen is None and text_doc and not too_small:
        # Text that does not fit in colour: the sharpest readable black-and-white
        # that stays within the target (the floor version is known to fit).
        for dpi in [d for d in dpis if d > floor_dpi] + [floor_dpi]:
            path = temp_path()
            size = _scan_pdf(pages, dpi, path)
            if size <= target or dpi == floor_dpi:
                chosen = (path, size)
                info.update(mode="1", dpi=dpi)
                break
            _remove(path)

    if chosen is None and not out_of_time():
        # Colour is too soft at this size. Greyscale gets a little more
        # resolution; black-and-white keeps text sharp on plain text pages.
        gray_dpi = best_dpi(lambda d: est(d, "L", Q_FLOOR) <= target)
        bw_dpi = None
        if text_doc:
            bw_dpi = best_dpi(lambda d: est_bw(d) <= target)
        info.update(gray_dpi=gray_dpi, bw_dpi=bw_dpi)

        # Plain text: crisp black-and-white reads far better than soft greyscale
        # when it gets clearly more resolution.
        use_bw = bool(bw_dpi) and (
            (bw_dpi >= 100 and (not gray_dpi or gray_dpi < 100))
            or (bw_dpi >= 70 and (not gray_dpi or bw_dpi >= gray_dpi * 1.5))
        )
        if use_bw:
            path = temp_path()
            size = _build_bw_pdf(pages.pictures(bw_dpi, "1"), sizes, path)
            plenty_of_room = size < 0.5 * target and (rgb_dpi or 0) >= 100
            if size <= target and not plenty_of_room:
                chosen = (path, size)
                info.update(mode="1", dpi=bw_dpi)
            else:
                _remove(path)    # lots of room left: keep the colours instead
        if chosen is None:
            options = [(rgb_dpi or 0, "RGB"), (gray_dpi or 0, "L")]
            dpi, mode = max(options, key=lambda o: (o[0] * (1.08 if o[1] == "L" else 1.0)))
            if dpi:
                result = finish_jpeg(dpi, mode)
                if result:
                    chosen = result[:2]
                    info.update(mode=mode, dpi=dpi, q=result[2])

    if chosen is None and not out_of_time():
        # Still nothing: accept rougher JPEG quality to keep more resolution.
        for mode in ("L",):
            dpi = best_dpi(lambda d: est(d, mode, 12) <= target)
            if dpi:
                result = finish_jpeg(dpi, mode, floor=12)
                if result:
                    chosen = result[:2]
                    info.update(mode=mode, dpi=dpi, q=result[2], note="rough quality")
                    break

    if chosen is None:
        # Last resort: smaller and smaller pictures until the target is met,
        # otherwise the smallest version possible.
        smallest = None
        for dpi in (26, 20, 15, 11):
            tiny = pages.pictures(dpi, "L")
            path = temp_path()
            size = _build_jpeg_pdf([_jpeg(p, 6) for p in tiny], sizes, path)
            if smallest is None or size < smallest[1]:
                _remove(smallest[0] if smallest else None)
                smallest = (path, size, dpi)
            else:
                _remove(path)
            if size <= target or out_of_time():
                break
        chosen = smallest[:2]
        info.update(mode="L", dpi=smallest[2], q=6, note="smallest possible")

    info["seconds"] = round(time.time() - started, 1)
    LAST_CHOICE.clear()
    LAST_CHOICE.update(info)

    shutil.move(chosen[0], output_pdf)    # works across different disks
    return os.path.getsize(output_pdf)
