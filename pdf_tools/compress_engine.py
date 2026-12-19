import pymupdf as fitz
from PIL import Image, ImageOps
import io
import os
import time
import shutil
import tempfile

# Rendering is the slow part on a small server, so each page is rendered ONCE
# (at the starting resolution). Lower resolutions are made by shrinking that
# picture, and the JPEG quality search only measures JPEG sizes - a PDF is
# built only a few times at the end to confirm the real size.

MAX_RENDER_PIXELS = 4_000_000   # per page, keeps memory small on big pages
TOTAL_RENDER_PIXELS = 8_000_000  # all pages together (they are held in memory)
PAGE_OVERHEAD = 700             # rough PDF bytes added per page
FILE_OVERHEAD = 1500            # rough PDF bytes added per file


def _remove(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def _start_dpi(target_kb):
    return 150  # always render once at 150 dpi; smaller sizes are made by shrinking
    if target_kb <= 20:
        return 72
    if target_kb <= 50:
        return 96
    if target_kb <= 100:
        return 120
    return 150


def _render_pages(input_pdf, dpi):
    """Render every page once. Returns [(PIL image, page_width, page_height)]."""
    doc = fitz.open(input_pdf)
    pages = []
    try:
        # Many pages share one memory budget so a long PDF cannot exhaust RAM.
        per_page_cap = max(150_000, min(MAX_RENDER_PIXELS, TOTAL_RENDER_PIXELS // max(1, len(doc))))
        for page in doc:
            rect = page.rect
            use_dpi = dpi
            pixels = (rect.width / 72 * use_dpi) * (rect.height / 72 * use_dpi)
            if pixels > per_page_cap:
                use_dpi = max(10, int(use_dpi * (per_page_cap / pixels) ** 0.5))
            pix = page.get_pixmap(dpi=use_dpi, alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            pages.append((img, rect.width, rect.height))
    finally:
        doc.close()
    return pages


def _jpeg(img, quality):
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    return buffer.getvalue()


def _build_pdf(jpegs, sizes, output_pdf):
    out = fitz.open()
    try:
        for data, (w, h) in zip(jpegs, sizes):
            new_page = out.new_page(width=w, height=h)
            new_page.insert_image(new_page.rect, stream=data)
        out.save(output_pdf, garbage=4, deflate=True)
    finally:
        out.close()
    return os.path.getsize(output_pdf)


def _bw_image(img):
    """Crisp black-and-white version of a page (best for text documents)."""
    gray = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    return gray.point(lambda p: 255 if p > 165 else 0).convert("1")


def _build_bw_pdf(images, sizes, output_pdf):
    """1-bit pages stored as CCITT Group 4 (the scanner format: tiny and sharp)."""
    from pypdf import PdfReader, PdfWriter
    writer = PdfWriter()
    for im, (w, h) in zip(images, sizes):
        buf = io.BytesIO()
        resolution = max(1.0, im.width / (w / 72.0))
        im.save(buf, format="PDF", resolution=resolution)
        buf.seek(0)
        writer.append(PdfReader(buf))
    with open(output_pdf, "wb") as handle:
        writer.write(handle)
    return os.path.getsize(output_pdf)


def _looks_like_text(pages):
    """True when the pages are mostly white/black (documents), not photos."""
    mids = total = 0
    for img, _, _ in pages:
        hist = img.convert("L").resize((200, 260)).histogram()
        total += sum(hist)
        mids += sum(hist[60:200])
    return total > 0 and (mids / total) < 0.25


def compress_to_target(input_pdf, output_pdf, target_kb, time_budget=110):
    """
    Last-resort compression: rebuilds the pages as pictures. Candidates are
    tried from MOST readable to least readable and the first one at or below
    the target wins (portals reject files even slightly over the limit):
    higher resolution first, text pages as crisp black-and-white, and only
    then heavier blur. Stops early when time_budget seconds are used.
    """
    started = time.time()
    target = int(target_kb * 1024)

    base_pages = _render_pages(input_pdf, 150)
    count = len(base_pages)
    sizes = [(w, h) for _, w, h in base_pages]
    overhead = FILE_OVERHEAD + PAGE_OVERHEAD * count
    text_doc = _looks_like_text(base_pages)
    out_dir = os.path.dirname(os.path.abspath(output_pdf)) or None

    def temp_path():
        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False, dir=out_dir)
        tmp.close()
        return tmp.name

    def pictures(dpi, mode, indices=None):
        """Pages shrunk to dpi (never enlarged). mode: RGB / L / 1.
        indices limits the work to some pages (used for quick size checks)."""
        result = []
        for number, (img, w, h) in enumerate(base_pages):
            if indices is not None and number not in indices:
                continue
            eff_dpi = img.width / (w / 72.0)
            scale = min(1.0, dpi / eff_dpi) if eff_dpi else 1.0
            pic = img
            if scale < 1.0:
                pic = img.resize(
                    (max(1, int(img.width * scale)), max(1, int(img.height * scale))),
                    Image.LANCZOS,
                )
            if mode == "L":
                pic = pic.convert("L")
            elif mode == "1":
                pic = _bw_image(pic)
            result.append(pic)
        return result

    best = {"path": None, "size": None}

    def remember(path, size):
        if best["path"] is None or size < best["size"]:
            _remove(best["path"])
            best["path"], best["size"] = path, size
        else:
            _remove(path)

    def sample_indices():
        """Up to 3 pages spread over the document."""
        if count <= 3:
            return set(range(count))
        return {0, count // 2, count - 1}

    def try_jpg(dpi, mode, q_min):
        # Quick check on a few pages: if even the lowest quality is far too
        # big, skip this candidate without processing every page.
        picks = sample_indices()
        sample = pictures(dpi, mode, picks)
        guess = sum(len(_jpeg(p, q_min)) for p in sample) * count / max(1, len(sample))
        if guess + overhead > target * 1.4:
            return None
        images = pictures(dpi, mode)

        def est(q):
            return sum(len(_jpeg(p, q)) for p in images) + overhead

        if est(q_min) > target:
            return None
        low, high, pick = q_min, 95, q_min
        while low <= high:
            q = (low + high) // 2
            if est(q) <= target:
                pick, low = q, q + 1
            else:
                high = q - 1
        q = pick
        while q >= max(5, q_min - 10):
            path = temp_path()
            size = _build_pdf([_jpeg(p, q) for p in images], sizes, path)
            if size <= target:
                return path, size
            remember(path, size)
            q -= 5
        return None

    def try_bw(dpi):
        path = temp_path()
        size = _build_bw_pdf(pictures(dpi, "1"), sizes, path)
        if size <= target:
            return path, size
        remember(path, size)
        return None

    # (kind, mode/-, dpi, minimum JPEG quality) - most readable first.
    plan = [
        ("jpg", "RGB", 150, 45), ("jpg", "RGB", 120, 45), ("jpg", "RGB", 100, 45),
        ("jpg", "L", 150, 45), ("jpg", "L", 120, 45), ("jpg", "L", 100, 45),
        ("bw", None, 150, 0), ("bw", None, 120, 0),
        ("jpg", "RGB", 85, 35), ("jpg", "L", 85, 35), ("jpg", "L", 72, 30),
        ("bw", None, 100, 0), ("bw", None, 85, 0), ("bw", None, 72, 0),
        ("jpg", "L", 60, 25), ("jpg", "L", 50, 15), ("bw", None, 60, 0),
        ("jpg", "L", 40, 5), ("bw", None, 50, 0), ("bw", None, 40, 0),
        ("jpg", "L", 30, 5), ("jpg", "L", 22, 5), ("jpg", "L", 16, 5),
    ]

    fitted = None
    for kind, mode, dpi, q_min in plan:
        if time.time() - started > time_budget:
            break
        if kind == "bw" and not text_doc:
            continue
        fitted = try_bw(dpi) if kind == "bw" else try_jpg(dpi, mode, q_min)
        if fitted:
            break

    if fitted:
        chosen = fitted
        _remove(best["path"])
    else:
        # Nothing fit: also build the smallest possible version and keep
        # whichever file is smaller.
        tiny = pictures(16, "L")
        path = temp_path()
        size = _build_pdf([_jpeg(p, 5) for p in tiny], sizes, path)
        remember(path, size)
        chosen = (best["path"], best["size"])

    shutil.move(chosen[0], output_pdf)   # works even across different disks
    return os.path.getsize(output_pdf)
