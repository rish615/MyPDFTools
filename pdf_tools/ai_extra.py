"""
Jobs Mantri ji AI does itself: password lock / unlock, text recognition (OCR),
and stamping a signature or a line of text on a page. Everything runs on this
server; nothing here talks to the AI service.
"""

import io
import time

import pikepdf
from PIL import Image, ImageChops, ImageFilter, ImageOps
from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

OCR_MAX_PAGES = 5
OCR_DPI = 170
OCR_TIME_BUDGET = 100      # seconds, well inside the web server's 180 second limit


class JobError(Exception):
    """A problem with a message that is safe to show to the visitor."""


# ---------------------------------------------------------------- passwords

def lock(data, password):
    with pikepdf.open(io.BytesIO(data)) as pdf:
        out = io.BytesIO()
        pdf.save(out, encryption=pikepdf.Encryption(user=password, owner=password, R=6))
    return out.getvalue()


def unlock(data, password):
    try:
        with pikepdf.open(io.BytesIO(data), password=password) as pdf:
            out = io.BytesIO()
            pdf.save(out)
    except pikepdf.PasswordError:
        raise JobError("That password is not correct.")
    return out.getvalue()


# ---------------------------------------------------------------- stamping

def _stamp(data, page_numbers, draw):
    """Calls draw(canvas, width, height) on a clear layer over each listed page (1-based)."""
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    for number in page_numbers:
        page = writer.pages[number - 1]
        page.transfer_rotation_to_content()
        box = page.cropbox
        layer = io.BytesIO()
        c = canvas.Canvas(layer, pagesize=(float(page.mediabox.right), float(page.mediabox.top)))
        c.translate(float(box.left), float(box.bottom))
        draw(c, float(box.width), float(box.height))
        c.save()
        page.merge_page(PdfReader(io.BytesIO(layer.getvalue())).pages[0])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def _place(position, page_w, page_h, w, h):
    margin = min(36, page_w * 0.06)
    x = {"left": margin, "center": (page_w - w) / 2, "right": page_w - w - margin}[position.split("-")[1]]
    y = margin if position.startswith("bottom") else page_h - h - margin
    return x, y


def signature_from_photo(data):
    """Keeps the ink and makes the paper see-through, then trims the empty edges."""
    with Image.open(io.BytesIO(data)) as opened:
        picture = ImageOps.exif_transpose(opened).convert("RGBA")
    picture.thumbnail((1200, 1200))
    if picture.getchannel("A").getextrema()[0] > 250:       # no transparency yet
        gray = picture.convert("L")
        paper = gray.filter(ImageFilter.BoxBlur(max(8, gray.width // 16)))
        ink = ImageChops.subtract(paper, gray)
        picture.putalpha(ink.point(lambda v: 0 if v < 22 else min(255, (v - 22) * 7)))
    box = picture.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
    if not box:
        raise JobError("I could not find a signature in that picture. Use a dark pen on plain white paper.")
    return picture.crop(box)


def sign(data, picture_bytes, pages, position, size):
    signature = signature_from_photo(picture_bytes)
    reader = ImageReader(signature)

    def draw(c, page_w, page_h):
        w = page_w * {"small": 0.16, "medium": 0.25, "large": 0.36}[size]
        h = w * signature.height / signature.width
        limit = page_h * 0.15
        if h > limit:
            w, h = w * limit / h, limit
        x, y = _place(position, page_w, page_h, w, h)
        c.drawImage(reader, x, y, w, h, mask="auto")

    return _stamp(data, pages, draw)


def add_text(data, text, pages, position):
    def draw(c, page_w, page_h):
        size = 12
        while size > 6 and c.stringWidth(text, "Helvetica", size) > page_w * 0.9:
            size -= 1
        x, y = _place(position, page_w, page_h, c.stringWidth(text, "Helvetica", size), size)
        c.setFont("Helvetica", size)
        c.drawString(x, y, text)

    return _stamp(data, pages, draw)


# ---------------------------------------------------------------- OCR

def _read_picture(image, textonly_pdf, seconds_left):
    import pytesseract
    from pdf_tools import ocr_engine      # noqa: F401  (sets the Windows path)
    try:
        if textonly_pdf:
            return pytesseract.image_to_pdf_or_hocr(
                image, extension="pdf", config="-c textonly_pdf=1 --dpi %d" % OCR_DPI, timeout=seconds_left)
        return pytesseract.image_to_string(image, timeout=seconds_left)
    except RuntimeError:
        raise JobError("Reading this scan is taking too long for the free server. Try one or two pages at a time.")


def ocr(data, is_pdf, as_text):
    """A searchable PDF (the page looks the same, the words can be selected) or plain text."""
    started = time.time()
    if not is_pdf:
        with Image.open(io.BytesIO(data)) as opened:
            picture = ImageOps.exif_transpose(opened).convert("RGB")
        picture.thumbnail((2200, 2200))
        if not as_text:      # turn the picture into a one-page PDF first
            page = io.BytesIO()
            picture.save(page, "PDF", resolution=OCR_DPI)
            return ocr(page.getvalue(), True, False)
        text = _read_picture(picture, False, OCR_TIME_BUDGET).strip()
        if not text:
            raise JobError("I could not find any readable English text.")
        return text.encode("utf-8")

    import fitz
    document = fitz.open(stream=data, filetype="pdf")
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    if len(writer.pages) > OCR_MAX_PAGES:
        raise JobError(f"Text recognition works on up to {OCR_MAX_PAGES} pages at a time. "
                       "Keep only the pages you need first.")
    found, words = [], 0
    for index, page in enumerate(writer.pages):
        left = OCR_TIME_BUDGET - (time.time() - started)
        if left < 5:
            raise JobError("Reading this scan is taking too long for the free server. Try fewer pages.")
        pixels = document[index].get_pixmap(dpi=OCR_DPI)
        with Image.open(io.BytesIO(pixels.tobytes("png"))) as opened:
            picture = opened.convert("L")
        text = _read_picture(picture, False, left) if as_text else None
        if as_text:
            found.append(text.strip())
            words += len(text.split())
            continue
        layer = PdfReader(io.BytesIO(_read_picture(picture, True, left))).pages[0]
        words += len((layer.extract_text() or "").split())
        page.transfer_rotation_to_content()
        box = page.cropbox
        sx = float(box.width) / float(layer.mediabox.width)
        sy = float(box.height) / float(layer.mediabox.height)
        page.merge_transformed_page(layer, (sx, 0, 0, sy, float(box.left), float(box.bottom)))
    if not words:
        raise JobError("I could not find any readable English text.")
    if as_text:
        return "\n\n".join(f"--- Page {n} ---\n{t}" for n, t in enumerate(found, 1)).encode("utf-8")
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()
