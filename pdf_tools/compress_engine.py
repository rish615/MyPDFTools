import pymupdf as fitz
from PIL import Image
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


def compress_to_target(input_pdf, output_pdf, target_kb, time_budget=110):
    """
    Last-resort compression: turns every page into a JPEG and picks the
    LARGEST quality whose PDF is still at or below the target (portals reject
    files even slightly over the limit). If a resolution cannot get under the
    target even at the lowest quality, it tries smaller pictures, then
    black-and-white-friendly grayscale. Stops early when time_budget seconds
    are used and returns the smallest file it has.
    """
    started = time.time()
    target = int(target_kb * 1024)

    base_pages = _render_pages(input_pdf, _start_dpi(target_kb))
    count = len(base_pages)
    sizes = [(w, h) for _, w, h in base_pages]
    overhead = FILE_OVERHEAD + PAGE_OVERHEAD * count

    best = None  # smallest PDF seen: (path, size)
    scales = [1.0, 0.75, 0.55, 0.4, 0.3]
    modes = ["RGB", "L"]   # colour first, grayscale only if colour cannot fit

    def keep_if_smaller(path, size):
        nonlocal best
        if best is None or size < best[1]:
            _remove(best[0] if best else None)
            best = (path, size)
        else:
            _remove(path)

    def try_build(jpegs):
        # Work files go next to the output (same disk), not in /tmp.
        tmp = tempfile.NamedTemporaryFile(
            suffix=".pdf", delete=False,
            dir=os.path.dirname(os.path.abspath(output_pdf)) or None)
        tmp.close()
        size = _build_pdf(jpegs, sizes, tmp.name)
        return tmp.name, size

    fitted = None  # (path, size) of the biggest PDF that fits

    for mode in modes:
        for scale in scales:
            if time.time() - started > time_budget:
                break

            images = []
            for img, _, _ in base_pages:
                pic = img
                if scale != 1.0:
                    pic = pic.resize(
                        (max(1, int(img.width * scale)), max(1, int(img.height * scale))),
                        Image.LANCZOS,
                    )
                if mode == "L":
                    pic = pic.convert("L")
                images.append(pic)

            def estimate(q):
                return sum(len(_jpeg(p, q)) for p in images) + overhead

            # Does the lowest quality even fit? If not, go to a smaller size.
            if estimate(5) > target:
                continue

            low, high, pick = 5, 95, 5
            while low <= high:
                q = (low + high) // 2
                if estimate(q) <= target:
                    pick, low = q, q + 1
                else:
                    high = q - 1

            # Confirm with the real PDF; step the quality down if it overshoots.
            q = pick
            while q >= 5:
                path, size = try_build([_jpeg(p, q) for p in images])
                if size <= target:
                    fitted = (path, size)
                    break
                keep_if_smaller(path, size)
                q -= 5
            if fitted:
                break
        if fitted:
            break

    if fitted:
        chosen = fitted
        if best:
            _remove(best[0])
    else:
        if best is None:
            # Nothing built (ran out of time or even the smallest did not fit):
            # produce the smallest possible version as a last attempt.
            gray = [p.convert("L").resize(
                (max(1, p.width // 3), max(1, p.height // 3)), Image.LANCZOS)
                for p, _, _ in base_pages]
            path, size = try_build([_jpeg(p, 5) for p in gray])
            best = (path, size)
        chosen = best

    shutil.move(chosen[0], output_pdf)   # works even across different disks
    return os.path.getsize(output_pdf)
