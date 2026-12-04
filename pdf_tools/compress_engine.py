
import pymupdf as fitz
from PIL import Image
import io
import os
import tempfile

def _render_pdf(input_pdf, output_pdf, dpi, quality):
    doc = fitz.open(input_pdf)
    out = fitz.open()

    for page in doc:
        pix = page.get_pixmap(dpi=dpi)

        img = Image.open(io.BytesIO(pix.tobytes("png")))

        if img.mode != "RGB":
            img = img.convert("RGB")

        buffer = io.BytesIO()
        img.save(
            buffer,
            format="JPEG",
            quality=quality,
            optimize=True
        )

        new_page = out.new_page(
            width=page.rect.width,
            height=page.rect.height
        )

        new_page.insert_image(
            page.rect,
            stream=buffer.getvalue()
        )

    out.save(output_pdf, garbage=4, deflate=True)
    out.close()
    doc.close()


def _remove(path):
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


def compress_to_target(input_pdf, output_pdf, target_kb):
    """
    Last-resort compression: re-renders every page as an image and searches for
    the best JPEG quality. It returns the LARGEST result that is still at or
    below the target (portals reject files even slightly over the limit). If
    the preset resolution cannot get under the target even at the lowest
    quality, it retries at lower resolutions.
    """

    target = target_kb * 1024

    # Starting resolution based on how small the target is
    if target_kb <= 20:
        dpi = 72
    elif target_kb <= 50:
        dpi = 96
    elif target_kb <= 100:
        dpi = 120
    else:
        dpi = 150

    dpis = [dpi]
    while dpis[-1] > 40:
        dpis.append(max(40, int(dpis[-1] * 0.7)))

    best_under = None      # (path, size) - biggest file that fits
    smallest_over = None   # (path, size) - smallest file if nothing fits

    for current_dpi in dpis:

        low, high = 5, 95

        for _ in range(7):

            if low > high:
                break

            quality = (low + high) // 2

            temp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
            temp.close()

            _render_pdf(input_pdf, temp.name, current_dpi, quality)

            size = os.path.getsize(temp.name)

            if size <= target:

                if best_under is None or size > best_under[1]:
                    _remove(best_under[0] if best_under else None)
                    best_under = (temp.name, size)
                else:
                    _remove(temp.name)

                low = quality + 1

            else:

                if smallest_over is None or size < smallest_over[1]:
                    _remove(smallest_over[0] if smallest_over else None)
                    smallest_over = (temp.name, size)
                else:
                    _remove(temp.name)

                high = quality - 1

        if best_under:
            break

    chosen = best_under or smallest_over

    for other in (best_under, smallest_over):
        if other and other is not chosen:
            _remove(other[0])

    os.replace(chosen[0], output_pdf)

    return os.path.getsize(output_pdf)
