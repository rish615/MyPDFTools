from flask import Flask, render_template, request, send_file
from flask import Flask, render_template, request, jsonify
from flask import redirect, Response, abort, make_response
from collections import deque
import zipfile
from pypdf import PdfWriter, PdfReader
import gzip
import os
import re
from urllib.parse import urlparse
import html
import time
import uuid
import shutil
import pikepdf
from PIL import Image
import io
import pymupdf as fitz
import base64
import json

import tools_data
from pdf_tools import text_rebuild
from pdf_tools import ai_assistant as _ai_assistant

from pdf_tools.compress_engine import compress_to_target, LAST_CHOICE
from pdf_tools.image_engine import compress_image_to_target, to_rgb, _best_quality_under, _encode
from PIL import ImageOps
from pdf_tools.jpg_to_pdf import images_to_pdf
from pdf_tools.pdf_to_jpg import pdf_to_images
from pdf_tools.ocr_engine import process_image_ocr
from pdf_tools.office_convert import (
    convert_with_libreoffice,
    convert_pdf_to_pdfa,
    convert_pdf_to_word,
    convert_pdf_to_excel,
)

app = Flask(__name__)

# Protect the small free server: no single upload (all files together) may be
# bigger than this, and one visitor may only send so many files per minute.
MAX_UPLOAD_MB = 25
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
RATE_LIMIT_PER_MIN = int(os.environ.get("RATE_LIMIT_PER_MIN", "40"))
MAX_IMAGE_PIXELS_ALLOWED = 36_000_000
MAX_RECOMPRESS_PIXELS = 12_000_000   # skip embedded pictures bigger than this when recompressing   # about 6000 x 6000; bigger pictures can exhaust server memory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# uploads/ is no longer written to (kept only so old leftovers get cleaned up).
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
# output/ only holds finished compressed PDFs, under random unguessable names.
OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")
# jobs/ holds one private temporary folder per request.
JOBS_FOLDER = os.path.join(BASE_DIR, "jobs")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(JOBS_FOLDER, exist_ok=True)

MAX_FILE_AGE_SECONDS = 60 * 60   # leftovers older than 1 hour are deleted
_last_sweep = 0.0


def _sweep_old_files():
    """Deletes old temporary files so the server disk never fills up."""
    global _last_sweep
    now = time.time()
    if now - _last_sweep < 600:
        return
    _last_sweep = now

    for folder in (JOBS_FOLDER, OUTPUT_FOLDER, UPLOAD_FOLDER):
        try:
            names = os.listdir(folder)
        except OSError:
            continue
        for name in names:
            path = os.path.join(folder, name)
            try:
                if now - os.path.getmtime(path) > MAX_FILE_AGE_SECONDS:
                    if os.path.isdir(path):
                        shutil.rmtree(path, ignore_errors=True)
                    else:
                        os.remove(path)
            except OSError:
                pass


@app.before_request
def _move_old_address_to_main_domain():
    """
    Once SITE_URL points at your own domain, anyone who opens the old
    <name>.onrender.com address is sent to the same page on the new domain.
    (Render's own health checks do not use that address, so they are not affected.)
    """
    main = urlparse(tools_data.SITE_URL)
    host = (request.host or "").split(":")[0].lower()
    if not main.hostname or main.hostname.endswith(".onrender.com"):
        return None
    if not host.endswith(".onrender.com"):
        return None
    target = main.scheme + "://" + main.netloc + request.full_path.rstrip("?")
    return redirect(target, code=301 if request.method in ("GET", "HEAD") else 308)


@app.before_request
def _housekeeping():
    _sweep_old_files()


# ---------------------------------------------------------------------------
# Friendly errors. Browsers get a page with PDF Mantri ji; fetch() based tools
# (which ask for JSON) keep getting {"error": "..."} as before.
# ---------------------------------------------------------------------------

_FRIENDLY_STATUSES = {400, 404, 413, 429, 500}
UNREADABLE_FILE_MESSAGE = (
    "This file could not be read. It may be damaged, locked with a password, "
    "or not a real file of this type. Please try another file."
)
_BAD_FILE_WORDS = re.compile(
    r"could not be read|corrupt|not a valid|invalid|damaged|password|encrypted|no pages|unreadable|did not pass",
    re.I,
)


def _wants_html():
    return "text/html" in request.headers.get("Accept", "")


def _error_style(message, status):
    """Picks Mantri ji's face, a clear title and a light joke for an error."""
    if status == 413:
        return dict(
            face="sad", title="That file is too big",
            message=message,
            joke="Mantri ji ki jholi chhoti hai, itna wazan nahi utha sakte!",
        )
    if status == 429:
        return dict(
            face="waiting", title="Too many requests, please slow down",
            message=message,
            joke="Mantri ji ko thoda saans lene do, phir kaam shuru!",
        )
    if status == 500:
        return dict(
            face="sad", title="Something went wrong on our side",
            message=message,
            joke="Server ne aaj thodi nautanki kar di, par Mantri ji haar nahi maante!",
        )
    if status == 404:
        return dict(
            face="sad", title="That file is no longer here",
            message=message,
            joke="Mantri ji ne dhoondha, par file chali gayi. Dobara try karein?",
        )
    if _BAD_FILE_WORDS.search(message):
        return dict(
            face="angry", title="We could not use that file",
            message=message,
            joke="Is file ne Mantri ji ka dimaag ghuma diya! Doosri file try karo.",
        )
    return dict(
        face="waiting", title="Please check and try again",
        message=message,
        joke="Mantri ji intezaar kar rahe hain, bas thoda sudhaar karke dobara try karo!",
    )


def _error_response(message, status=400):
    """An error page for browsers, or JSON for fetch() based tools."""
    if _wants_html():
        response = make_response(render_template("error.html", status=status, **_error_style(message, status)), status)
    else:
        response = make_response(jsonify({"error": message}), status)
    if status == 429:
        response.headers["Retry-After"] = "60"
    return response


@app.errorhandler(413)
def _too_large(_e):
    return _error_response(
        "Uploads can be up to %d MB in total. Please split the PDF, compress the images, "
        "or choose a smaller file, then try again." % MAX_UPLOAD_MB,
        413,
    )


@app.errorhandler(500)
def _server_error(_e):
    return _error_response(
        "We could not finish this. Please try again in a moment, or try a different file. "
        "If it keeps happening, email us and we will look into it.",
        500,
    )


_rate_hits = {}


def _client_ip():
    forwarded = request.headers.get("X-Forwarded-For", "")
    return (forwarded.split(",")[0].strip() or request.remote_addr or "unknown")


@app.before_request
def _limit_uploads_per_visitor():
    """At most RATE_LIMIT_PER_MIN file submissions a minute from one visitor."""
    if request.method != "POST" or RATE_LIMIT_PER_MIN <= 0:
        return None
    # Mantri ji AI calls the tools from inside this server; it has its own daily limit.
    if request.environ.get("pjp.internal") == _ai_assistant.INTERNAL_KEY:
        return None
    now = time.time()
    ip = _client_ip()
    hits = _rate_hits.setdefault(ip, deque())
    while hits and now - hits[0] > 60:
        hits.popleft()
    if len(hits) >= RATE_LIMIT_PER_MIN:
        return _error_response(
            "You are sending files very quickly. Please wait about a minute and try again.", 429
        )
    hits.append(now)
    if len(_rate_hits) > 5000:        # forget visitors who have gone quiet
        for key in [k for k, v in _rate_hits.items() if not v or now - v[-1] > 60]:
            _rate_hits.pop(key, None)
    return None


@app.after_request
def _finish_response(response):
    """
    1. Plain-text error messages returned by the tools become a friendly page
       for browsers that navigated to them (forms), without touching fetch() tools.
    2. The loading screen (static/js/mantri.js) stays up while a file is processed.
       A downloaded file does not reload the page, so the browser cannot tell the
       work has finished. We echo the page's random token back in a short-lived
       cookie as soon as the server answers, and the page watches for it. A token
       ending in "ok" means a file is on its way, so the page can say "done".
    """
    # Raw library errors ("Something went wrong: Stream has ended ...") mean
    # the file itself could not be used: say that in plain words.
    if (
        response.status_code in (400, 500)
        and response.mimetype == "text/html"
        and not response.direct_passthrough
        and not _wants_html()
    ):
        raw = response.get_data(as_text=True).strip()
        if raw.startswith("Something went wrong"):
            response.set_data(UNREADABLE_FILE_MESSAGE)

    if (
        response.status_code in _FRIENDLY_STATUSES
        and response.mimetype == "text/html"
        and not response.direct_passthrough
        and _wants_html()
    ):
        body = response.get_data(as_text=True).strip()
        if body.startswith("Something went wrong") and response.status_code in (400, 500):
            body = UNREADABLE_FILE_MESSAGE
        if body and not body.startswith("<") and len(body) < 600:
            response = make_response(
                render_template("error.html", status=response.status_code,
                                **_error_style(body, response.status_code)),
                response.status_code,
            )

    if request.method == "POST" and response.status_code not in (413, 429):
        try:
            token = request.form.get("pjp_token", "")
        except Exception:
            token = ""
        if re.fullmatch(r"[A-Za-z0-9]{6,64}", token):
            is_file = response.status_code < 400 and "attachment" in response.headers.get("Content-Disposition", "")
            response.set_cookie("pjp_done", token + ("ok" if is_file else ""), max_age=120, path="/", samesite="Lax")
    return response


_COMPRESSIBLE = {
    "text/html", "text/css", "text/plain", "text/xml", "application/xml",
    "application/javascript", "text/javascript", "application/json",
    "image/svg+xml",
}


def _speed_up(response):
    """Smaller text downloads (gzip) and browser caching for static files.
    Both make the site feel faster on slow phones and connections."""
    try:
        # Static files may be kept by the browser for a day; files whose URL
        # carries ?v=N change address when they change.
        if request.path.startswith("/static/") and response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=86400"

        if (
            response.status_code != 200
            or response.headers.get("Content-Encoding")
            or "gzip" not in request.headers.get("Accept-Encoding", "").lower()
            or response.mimetype not in _COMPRESSIBLE
            or "attachment" in response.headers.get("Content-Disposition", "")
            or request.headers.get("Range")
        ):
            return response
        if response.direct_passthrough:
            response.direct_passthrough = False
        data = response.get_data()
        if len(data) < 1000 or len(data) > 2_000_000:
            return response
        response.set_data(gzip.compress(data, compresslevel=6))
        response.headers["Content-Encoding"] = "gzip"
        response.headers["Content-Length"] = str(len(response.get_data()))
        response.headers.add("Vary", "Accept-Encoding")
    except Exception:
        app.logger.exception("speed-up step skipped")
    return response


# Only successful (200) text responses are changed, so the error pages and the
# download cookie handled in _finish_response are not affected.
app.after_request(_speed_up)


def new_job():
    """A fresh private folder for one request, so users never share files."""
    job = os.path.join(JOBS_FOLDER, uuid.uuid4().hex)
    os.makedirs(job)
    return job


def safe_ext(filename, allowed, default):
    """Extension taken from an upload's name, only if it is one we expect."""
    ext = os.path.splitext(filename or "")[1].lower()
    return ext if ext in allowed else default


_BAD_NAME_CHARS = set('<>:"/\\|?*')


def download_name_for(filename, new_ext, fallback):
    """Friendly download name: the upload's own name with a new extension."""
    base = (filename or "").replace("\\", "/").split("/")[-1]
    stem = os.path.splitext(base)[0]
    stem = "".join(
        ch for ch in stem if ch not in _BAD_NAME_CHARS and ord(ch) >= 32
    ).strip()
    return (stem or fallback) + new_ext


def _output_problem(path):
    """
    Opens the finished file before it is sent. Returns None when it is fine,
    or a short reason when it is broken, so nobody downloads a damaged file.
    """
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            reader = PdfReader(path)
            if not reader.is_encrypted and len(reader.pages) < 1:
                return "the PDF has no pages"
        elif ext in (".jpg", ".jpeg", ".png", ".webp"):
            with Image.open(path) as picture:
                picture.verify()
        elif ext in (".zip", ".docx", ".xlsx", ".pptx"):
            with zipfile.ZipFile(path) as archive:
                if archive.testzip() is not None:
                    return "the file is damaged"
    except Exception:
        return "the file could not be opened"
    return None


OUTPUT_CHECK_MESSAGE = (
    "The result did not pass our check, so we did not send a damaged file. "
    "Please try again, or try a different file."
)


def _pdf_bytes_ok(buffer):
    """True when an in-memory PDF opens. (Password-protected output is accepted as is.)"""
    try:
        buffer.seek(0)
        reader = PdfReader(buffer)
        ok = reader.is_encrypted or len(reader.pages) >= 1
    except Exception:
        ok = False
    buffer.seek(0)
    return ok


def _send_pdf_checked(buffer, name):
    if not _pdf_bytes_ok(buffer):
        return _error_response(OUTPUT_CHECK_MESSAGE, 500)
    return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name=name)


def _pixels_too_many(file_storage):
    """True when an uploaded picture is large enough to risk running the server out of memory."""
    try:
        file_storage.stream.seek(0)
        with Image.open(file_storage.stream) as picture:
            too_big = picture.width * picture.height > MAX_IMAGE_PIXELS_ALLOWED
        file_storage.stream.seek(0)
        return too_big
    except Exception:
        try:
            file_storage.stream.seek(0)
        except Exception:
            pass
        return False


def send_and_cleanup(job, path, download_name):
    """Sends a file, then deletes the request's temporary folder."""
    problem = _output_problem(path)
    if problem:
        shutil.rmtree(job, ignore_errors=True)
        return _error_response(OUTPUT_CHECK_MESSAGE, 500)
    response = send_file(path, as_attachment=True, download_name=download_name)
    # send_file marks responses "direct passthrough", which makes the web
    # server skip call_on_close callbacks. Turning that off (the file is still
    # streamed, not loaded into memory) lets the cleanup below actually run.
    response.direct_passthrough = False
    response.call_on_close(lambda: shutil.rmtree(job, ignore_errors=True))
    return response


def parse_page_list(text, total, allow_reverse=False):
    """
    Turns "1, 3, 5-7" into 0-based page indexes. Raises ValueError with a
    message that is safe to show the user.
    """
    pages = []

    for part in text.split(","):
        part = part.strip()
        if not part:
            continue

        if "-" in part:
            first, last = part.split("-", 1)
            try:
                start, end = int(first.strip()), int(last.strip())
            except ValueError:
                raise ValueError(
                    f'"{part}" is not a valid page range. Examples: 5-6 or 1,3,5-7.'
                )
            if start > end and not allow_reverse:
                raise ValueError(
                    f'"{part}" is not valid: the first page must not be higher than the last.'
                )
            step = 1 if start <= end else -1
            numbers = range(start, end + step, step)
        else:
            try:
                numbers = [int(part)]
            except ValueError:
                raise ValueError(
                    f'"{part}" is not a valid page number. Examples: 5-6 or 1,3,5-7.'
                )

        for number in numbers:
            if number < 1 or number > total:
                raise ValueError(
                    f"Page {number} does not exist. This PDF has {total} pages."
                )
            pages.append(number - 1)

    if not pages:
        raise ValueError("Please enter at least one page number.")

    return pages


@app.route("/")
def home():
    return render_template(
        "index.html",
        seo=tools_data.seo_for_home(),
        categories=tools_data.tools_by_category(),
    )

@app.route("/merge-page")
def merge_page():
    return render_template("merge.html")

@app.route("/split-page")
def split_page():
    return render_template("split.html")

@app.route("/compress-page")
def compress_page():
    return render_template("compress.html")

@app.route("/image-compress-page")
def image_compress_page():
    return render_template("image_compress.html")

@app.route("/jpg-to-pdf-page")
def jpg_to_pdf_page():
    return render_template("jpg_to_pdf.html")

@app.route("/pdf-to-jpg-page")
def pdf_to_jpg_page():
    return render_template("pdf_to_jpg.html")

@app.route("/editor")
def editor():
    # The editor itself is an app screen with almost no text, so search engines
    # are pointed at the /edit-pdf landing page instead.
    seo = {
        "title": "PDF Editor - PDFJantaParty",
        "description": "Edit a PDF in your browser.",
        "canonical": tools_data.canonical("/editor"),
        "noindex": True,
        "schema": [],
    }
    return render_template("editor.html", seo=seo)

# ArziPilot: add one line here for each new exam, plus its template.
ARZIPILOT_EXAMS = [
    {"slug": "ssc-mts", "name": "SSC MTS and Havaldar", "tags": "ssc mts havaldar multi tasking staff cbic cbn",
     "note": "Rules from the 2025 notice", "template": "form_helper.html",
     "title": "SSC MTS checklist and signature maker - ArziPilot",
     "description": "SSC MTS form preparation: checklist, signature in 10 to 20 KB and photo practice. Your files stay on your phone."},
]

def _arzipilot_seo(path, title, description):
    # Preview pages: kept out of Google for now.
    return {"title": title, "description": description, "canonical": tools_data.canonical(path),
            "noindex": True, "schema": []}

@app.route("/arzipilot")
def arzipilot():
    seo = _arzipilot_seo("/arzipilot", "ArziPilot - choose your exam",
                         "Search your exam and get ready to fill its form.")
    return render_template("arzipilot.html", seo=seo, exams=ARZIPILOT_EXAMS)

@app.route("/arzipilot/card")
def arzipilot_card():
    seo = _arzipilot_seo("/arzipilot/card", "Customer Card - ArziPilot",
                         "Type your details once, then copy them into any form. They stay on your device.")
    return render_template("customer_card.html", seo=seo)

@app.route("/arzipilot/chat")
def arzipilot_chat():
    seo = _arzipilot_seo("/arzipilot/chat", "Ask ArziPilot - AI chat",
                         "Ask ArziPilot about forms, exams, studies or anything else.")
    return render_template("arzipilot_chat.html", seo=seo)

@app.route("/arzipilot/practice")
def arzipilot_practice():
    seo = _arzipilot_seo("/arzipilot/practice", "Practice form - ArziPilot",
                         "A practice form to try ArziPilot autofill. Nothing is submitted.")
    return render_template("practice_form.html", seo=seo)

@app.route("/arzipilot/<slug>")
def arzipilot_exam(slug):
    exam = next((e for e in ARZIPILOT_EXAMS if e["slug"] == slug), None)
    if exam is None:
        return redirect("/arzipilot")
    seo = _arzipilot_seo("/arzipilot/" + slug, exam["title"], exam["description"])
    return render_template(exam["template"], seo=seo)

@app.route('/remove-pages-page')
def remove_pages_page():
    return render_template('remove_pages.html')

@app.route('/rearrange-pages-page')
def rearrange_pages_page():
    return render_template('rearrange_pages.html')

# Page Routes
@app.route('/protect-pdf-page')
def protect_pdf_page():
    return render_template('protect_pdf.html')

@app.route('/unlock-pdf-page')
def unlock_pdf_page():
    return render_template('unlock_pdf.html')

@app.route('/sign-fill-page')
def sign_fill_page():
    return render_template('sign_fill.html')

@app.route('/redact-pdf-page')
def redact_pdf_page():
    return render_template('redact_pdf.html')


@app.route("/merge", methods=["POST"])
def merge_pdf():

    files = [f for f in request.files.getlist("pdfs") if f and f.filename]

    if not files:
        return "Please select at least one PDF file.", 400

    job = new_job()

    try:
        writer = PdfWriter()

        for index, file in enumerate(files):
            path = os.path.join(job, f"part_{index}.pdf")
            file.save(path)

            try:
                writer.append(path)
            except Exception:
                shutil.rmtree(job, ignore_errors=True)
                name = html.escape(os.path.basename(file.filename))
                return (
                    f"Could not read '{name}'. Please make sure it is a valid "
                    "PDF that is not password-protected.",
                    400,
                )

        output_path = os.path.join(job, "merged.pdf")

        with open(output_path, "wb") as output_file:
            writer.write(output_file)

        return send_and_cleanup(job, output_path, "merged.pdf")

    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Something went wrong while merging: {html.escape(str(e))}", 500


@app.route("/split", methods=["POST"])
def split_pdf():

    file = request.files.get("pdf")
    pages_input = request.form.get("pages", "").strip()

    if not file or file.filename == "":
        return "Please select a PDF file.", 400

    if not pages_input:
        return "Please enter the pages you want to extract.", 400

    job = new_job()
    input_path = os.path.join(job, "input.pdf")
    file.save(input_path)

    try:
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)

        try:
            selected = sorted(set(parse_page_list(pages_input, total_pages)))
        except ValueError as e:
            shutil.rmtree(job, ignore_errors=True)
            return html.escape(str(e)), 400

        writer = PdfWriter()

        for index in selected:
            writer.add_page(reader.pages[index])

        output_path = os.path.join(job, "extracted_pages.pdf")

        with open(output_path, "wb") as output_file:
            writer.write(output_file)

        return send_and_cleanup(job, output_path, "extracted_pages.pdf")

    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Something went wrong: {html.escape(str(e))}", 500

def compress_image_data(image_data, quality):
    """
    Compress image data using JPEG compression.
    Returns compressed image bytes.
    """

    image = Image.open(io.BytesIO(image_data))

    # Convert formats that JPEG doesn't support
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")

    output = io.BytesIO()

    image.save(
        output,
        format="JPEG",
        quality=quality,
        optimize=True
    )

    return output.getvalue()

def try_compress_image(image_data, quality):
    try:
        return compress_image_data(image_data, quality)
    except Exception:
        return None

def recompress_pdf_images(input_path, output_path, quality=60, scale=1.0):
    """
    Recompress images inside a PDF using PyMuPDF + Pillow.
    """

    doc = fitz.open(input_path)

    try:
        for page in doc:

            images = page.get_images(full=True)

            for image in images:

                xref = image[0]

                # A tiny file can hold a gigantic (mostly blank) picture; opening
                # it would use hundreds of MB and crash the small server.
                try:
                    if int(image[2]) * int(image[3]) > MAX_RECOMPRESS_PIXELS:
                        continue
                except (TypeError, ValueError, IndexError):
                    pass

                try:
                    pix = fitz.Pixmap(doc, xref)

                    if pix.width < 50 or pix.height < 50:
                        continue

                    # Get image data as PNG first
                    image_data = pix.tobytes("png")

                    pil_image = Image.open(
                        io.BytesIO(image_data)
                    )

                    # Convert to RGB for JPEG
                    if pil_image.mode != "RGB":
                        pil_image = pil_image.convert("RGB")

                    # Reduce dimensions
                    if scale < 1.0:
                        new_width = max(
                            1,
                            int(pil_image.width * scale)
                        )

                        new_height = max(
                            1,
                            int(pil_image.height * scale)
                        )

                        pil_image = pil_image.resize(
                            (new_width, new_height),
                            Image.Resampling.LANCZOS
                        )

                    # Compress as JPEG
                    output = io.BytesIO()

                    pil_image.save(
                        output,
                        format="JPEG",
                        quality=quality,
                        optimize=True
                    )

                    image_bytes = output.getvalue()

                    page.replace_image(
                        xref,
                        stream=image_bytes
                    )

                except Exception:
                    # Skip images that cannot be safely processed
                    continue

        doc.save(
            output_path,
            garbage=4,
            deflate=True,
            clean=True
        )

    finally:
        doc.close()

def _image_bytes_in_pdf(path):
    """Total stored size of the pictures inside a PDF (0 for a text-only PDF).
    Used to skip picture-shrinking passes that cannot help. Returns None if it
    cannot be worked out, in which case nothing is skipped."""
    try:
        doc = fitz.open(path)
        seen = set()
        total = 0
        try:
            for page in doc:
                for img in page.get_images(full=True):
                    xref = img[0]
                    if xref in seen:
                        continue
                    seen.add(xref)
                    try:
                        total += len(doc.xref_stream_raw(xref))
                    except Exception:
                        pass
        finally:
            doc.close()
        return total
    except Exception:
        return None


@app.route("/compress", methods=["POST"])
def compress_pdf():

    file = request.files.get("pdf")
    target_size = request.form.get("target_size", "")

    if not file or file.filename == "":
        return "Please select a PDF file.", 400

    if target_size == "custom":
        custom_size = request.form.get("custom_size", "").strip()

        if not custom_size:
            return "Please enter a custom target size.", 400

        try:
            target_kb = float(custom_size)
        except ValueError:
            return "Please enter a valid target size.", 400
    else:
        try:
            target_kb = float(target_size)
        except ValueError:
            return "Invalid target size.", 400

    if not (10 <= target_kb < 10**7):
        return "Please choose a target size of at least 10 KB.", 400

    target_bytes = int(target_kb * 1024)

    job = new_job()
    input_path = os.path.join(job, "input.pdf")
    file.save(input_path)

    # The finished file gets a random name, so only the person who compressed
    # it (who is given the link below) can download it.
    token = uuid.uuid4().hex
    final_path = os.path.join(OUTPUT_FOLDER, token + ".pdf")
    rasterized = False
    extras = {}          # readable copies, when the target is too small to read
    rebuilt_path = None  # typed PDFs: smaller copy that keeps real, sharp text

    try:

        # -------------------------------------------------
        # Attempt 1: Lossless PDF optimization
        # -------------------------------------------------

        lossless_path = os.path.join(job, "lossless.pdf")

        with pikepdf.open(input_path) as pdf:

            original_pages = len(pdf.pages)

            pdf.save(
                lossless_path,
                compress_streams=True,
                object_stream_mode=pikepdf.ObjectStreamMode.generate
            )

        lossless_size = os.path.getsize(lossless_path)
        # Re-saving can occasionally grow a file: then the upload itself is best.
        if lossless_size > os.path.getsize(input_path):
            shutil.copyfile(input_path, lossless_path)
            lossless_size = os.path.getsize(lossless_path)

        best_path = lossless_path
        best_size = lossless_size

        if lossless_size > target_bytes:

            # -------------------------------------------------
            # Attempt 2+: Image recompression
            # -------------------------------------------------

            if target_kb <= 20:
                compression_settings = [
                    (30, 0.60),
                    (25, 0.50),
                    (20, 0.40),
                    (15, 0.35),
                    (10, 0.30),
                    (8, 0.25)
                ]
            elif target_kb <= 50:
                compression_settings = [
                    (40, 0.80),
                    (35, 0.70),
                    (30, 0.60),
                    (25, 0.50),
                    (20, 0.45)
                ]
            else:
                compression_settings = [
                    (80, 1.0),
                    (70, 1.0),
                    (60, 1.0),
                    (50, 1.0),
                    (40, 1.0),
                    (30, 1.0),
                    (25, 0.85),
                    (20, 0.75)
                ]

            # Pictures make up little of this file (or there are none): shrinking
            # them cannot reach the target, so go straight to the last resort
            # instead of spending a minute on passes that change nothing.
            image_bytes = _image_bytes_in_pdf(input_path)
            if image_bytes is not None and image_bytes < 0.25 * lossless_size:
                compression_settings = []

            # A scan with very little room per page: these passes cannot get
            # there readably and waste a minute. Go straight to the page rebuild.
            if (image_bytes is not None and image_bytes > 0.8 * lossless_size
                    and target_kb / max(1, original_pages) < 60):
                compression_settings = []

            # Typed PDFs: most of the weight is often the fonts. Swapping them
            # for standard ones keeps the text perfectly sharp and selectable.
            if image_bytes is None or image_bytes < 0.25 * lossless_size:
                candidate = os.path.join(job, "rebuilt.pdf")
                if text_rebuild.rebuild(input_path, candidate, target_bytes):
                    rebuilt_path = candidate
                    rebuilt_size = os.path.getsize(candidate)
                    if rebuilt_size < best_size:
                        best_path, best_size = candidate, rebuilt_size
                    if rebuilt_size <= target_bytes:
                        compression_settings = []

            stalled = 0
            previous_size = None

            for index, (quality, scale) in enumerate(compression_settings):

                attempt_path = os.path.join(job, f"attempt_{index}.pdf")

                recompress_pdf_images(
                    input_path,
                    attempt_path,
                    quality=quality,
                    scale=scale
                )

                if not os.path.exists(attempt_path):
                    continue

                attempt_size = os.path.getsize(attempt_path)

                # Keep the smallest result
                if attempt_size < best_size:
                    best_size = attempt_size
                    best_path = attempt_path

                # Stop as soon as target is reached
                if attempt_size <= target_bytes:
                    best_path = attempt_path
                    best_size = attempt_size
                    break

                # Two passes in a row that barely shrink the file: more
                # passes will not help either.
                if previous_size is not None and attempt_size >= previous_size * 0.97:
                    stalled += 1
                else:
                    stalled = 0
                previous_size = attempt_size
                if stalled >= 2:
                    break

            # -------------------------------------------------
            # Last resort: the PDF has little or no image data to shrink
            # (for example a text-only PDF), so turn the pages into
            # compressed images. This reaches the target size, but the
            # text can no longer be selected or copied.
            # -------------------------------------------------

            if best_size > target_bytes:
                try:
                    fallback_path = os.path.join(job, "rasterized.pdf")
                    fallback_size = compress_to_target(
                        input_path,
                        fallback_path,
                        int(target_kb),
                        extras=extras,
                        typed=(image_bytes is not None
                               and image_bytes < 0.25 * lossless_size)
                    )
                    # Only use it if it is a real PDF with every page.
                    with pikepdf.open(fallback_path) as check:
                        fallback_ok = len(check.pages) == original_pages
                    if fallback_ok and fallback_size < best_size:
                        best_path = fallback_path
                        best_size = fallback_size
                        rasterized = True
                except Exception:
                    app.logger.exception("Compress fallback failed")

        shutil.copyfile(best_path, final_path)

        original_size = os.path.getsize(input_path)
        compressed_size = os.path.getsize(final_path)

        # -------------------------------------------------
        # Result page
        # -------------------------------------------------

        if compressed_size <= target_bytes:

            message = (
                "<p style='color: green;'>"
                "Target size reached successfully!"
                "</p>"
            )

            if rasterized:
                message += (
                    "<p style='color: #555; max-width: 520px; margin: 10px auto;'>"
                    "To reach this size, the pages were converted to images, so "
                    "the text in this PDF can no longer be selected or copied."
                    "</p>"
                )

        else:

            message = (
                "<p style='color: #c0392b;'>"
                "The target could not be reached for this file. This is the "
                "smallest version we could make. Split the PDF and upload "
                "fewer pages, or allow a larger size."
                "</p>"
            )

        if rebuilt_path and best_path == rebuilt_path:
            message += (
                "<p style='color: #555; max-width: 520px; margin: 10px auto;'>"
                "Your text is still sharp and selectable. To save space, standard "
                "fonts were used, and at very small sizes pale table lines and "
                "shading are left out. Please check the file once."
                "</p>"
            )

        choices = ""
        unreadable = rasterized and bool(LAST_CHOICE.get("too_small"))
        if unreadable:
            # Readable options, never bigger than the file that was uploaded.
            offers = []
            for key, label in (("bw", "Readable black &amp; white"), ("colour", "Readable colour")):
                if key in extras and os.path.getsize(extras[key]) < lossless_size:
                    offers.append((label, extras[key]))
            if rebuilt_path and os.path.getsize(rebuilt_path) < lossless_size:
                offers.append(("Sharp text, smaller file", rebuilt_path))
            else:
                offers.append(("Original quality, text stays sharp", lossless_path))
            offers.sort(key=lambda offer: os.path.getsize(offer[1]))
            buttons = ""
            readable_kb = int(os.path.getsize(offers[0][1]) / 1024) + 1
            for label, source in offers:
                extra_token = uuid.uuid4().hex
                extra_path = os.path.join(OUTPUT_FOLDER, extra_token + ".pdf")
                shutil.copyfile(source, extra_path)
                buttons += (
                    f"<a href='/download-compressed/{extra_token}' style='display:inline-block;margin:6px;"
                    f"padding:12px 22px;border:2px solid #1a3a78;color:#1a3a78;border-radius:8px;"
                    f"background:#fff;text-decoration:none;font-weight:bold;'>{label} "
                    f"({os.path.getsize(extra_path) / 1024:.0f} KB)</a>"
                )
            choices = (
                f"<div data-readable-kb='{readable_kb}' style='background:#fff3cd;color:#6b5200;"
                "border:1px solid #ffe08a;border-radius:10px;padding:14px;max-width:560px;margin:24px auto;'>"
                f"<p style='margin:0 0 8px;'><strong>Warning:</strong> {target_kb:g} KB is too small for "
                f"{original_pages} page{'s' if original_pages != 1 else ''}. The text may not be readable, "
                "so check the file before you submit it anywhere.</p>"
                "<p style='margin:0 0 8px;'>Readable option:</p>"
                f"{buttons}</div>"
            )

        return f"""
        <!DOCTYPE html>
        <html>

        <head>
            <title>Compression Result</title>
            <meta name="robots" content="noindex">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <link rel="stylesheet" href="/static/css/mantri.css?v=7">
        </head>

        <body style="
            font-family: Arial;
            text-align: center;
            padding: 50px;
        ">

            <main class="result-card">

            <h1>PDF Compression Complete</h1>

            <p>
                Original size:
                <strong>
                    {original_size / 1024:.1f} KB
                </strong>
            </p>

            <p>
                Final size:
                <strong>
                    {compressed_size / 1024:.1f} KB
                </strong>
            </p>

            <p>
                Target size:
                <strong>
                    {target_kb:g} KB
                </strong>
            </p>

            {message}

            <a id="dlLink" href="/download-compressed/{token}"
               style="
               display: inline-block;
               background: #e63946;
               color: white;
               padding: 15px 30px;
               text-decoration: none;
               border-radius: 8px;
               ">
                Download Compressed PDF
            </a>

            {choices}

            <p style="color: #777; font-size: 14px;">
                This download link works for about an hour.
            </p>

            <br>

            <a href="/compress-pdf">
                Compress another PDF
            </a>

            </main>

            <script src="/static/js/mantri.js?v=5"></script>
            <script>
                document.getElementById("dlLink").addEventListener("click", function () {{
                    setTimeout(function () {{
                        if (window.Mantri) Mantri.celebrate();
                    }}, 250);
                }});
            </script>

        </body>

        </html>
        """

    except Exception as e:

        return f"""
        <h2>Compression failed</h2>
        <p>{html.escape(str(e))}</p>
        <a href="/compress-pdf">
            Try again
        </a>
        """, 500

    finally:

        shutil.rmtree(job, ignore_errors=True)
        for leftover in extras.values():
            if os.path.exists(leftover):
                os.remove(leftover)


@app.route("/download-compressed/<token>")
def download_compressed(token):

    if not re.fullmatch(r"[0-9a-f]{32}", token):
        return "Compressed PDF not found.", 404

    output_path = os.path.join(OUTPUT_FOLDER, token + ".pdf")

    if not os.path.exists(output_path):
        return "This download has expired. Please compress the PDF again.", 404

    if _output_problem(output_path):
        return _error_response(OUTPUT_CHECK_MESSAGE, 500)

    return send_file(
        output_path,
        as_attachment=True,
        download_name="compressed.pdf"
    )


@app.route("/download-compressed")
def download_compressed_old_link():
    # Old links had no private token; send people back to the tool.
    return redirect("/compress-pdf")

@app.route("/compress-image", methods=["POST"])
def compress_image():

    image = request.files.get("image")

    if not image or image.filename == "":
        return "Please select an image.", 400

    target = request.form.get("target", "")

    if target == "custom":
        raw_target = request.form.get("custom_kb", "").strip()

        if not raw_target:
            return "Enter custom KB.", 400
    else:
        raw_target = target.strip()

        if not raw_target:
            return "Please choose a target size.", 400

    try:
        target_kb = int(float(raw_target))
    except (ValueError, OverflowError):
        return "Please enter the target size as a number of KB.", 400

    if target_kb < 5:
        return "Please choose a target size of at least 5 KB.", 400

    if _pixels_too_many(image):
        return ("That picture is too large to process here (over 36 megapixels). "
                "Please make it smaller first, for example with your phone's resize option."), 400

    job = new_job()
    input_path = os.path.join(job, "image_input")
    output_path = os.path.join(job, "compressed_image.jpg")

    image.save(input_path)

    try:
        compress_image_to_target(
            input_path,
            output_path,
            target_kb
        )
    except Exception:
        shutil.rmtree(job, ignore_errors=True)
        return (
            "That file could not be read as an image. "
            "Please upload a JPG, PNG or WebP picture.",
            400,
        )

    return send_and_cleanup(job, output_path, f"image_{target_kb}KB.jpg")

@app.route("/resize-image-action", methods=["POST"])
def resize_image_action():
    """Photo or signature resized to an exact width x height in pixels (JPG out)."""
    upload = request.files.get("file")
    if not upload or not upload.filename:
        return jsonify({"error": "Please choose a picture first."}), 400

    try:
        width = int(float(request.form.get("width", "")))
        height = int(float(request.form.get("height", "")))
    except (ValueError, OverflowError):
        return jsonify({"error": "Enter the width and height as whole numbers of pixels."}), 400
    if not (10 <= width <= 5000 and 10 <= height <= 5000):
        return jsonify({"error": "Width and height must each be between 10 and 5000 pixels."}), 400

    mode = request.form.get("mode", "fit")
    if mode not in ("fit", "crop", "stretch"):
        mode = "fit"

    max_kb = None
    raw_kb = request.form.get("max_kb", "").strip()
    if raw_kb:
        try:
            max_kb = int(float(raw_kb))
        except (ValueError, OverflowError):
            return jsonify({"error": "The size limit must be a number of KB, or leave it empty."}), 400
        if max_kb < 5:
            return jsonify({"error": "The size limit must be at least 5 KB, or leave it empty."}), 400

    if _pixels_too_many(upload):
        return jsonify({"error": "That picture is too large to process here (over 36 megapixels). "
                                 "Please make it smaller first."}), 400

    try:
        with Image.open(upload.stream) as opened:
            picture = to_rgb(opened)
    except Exception:
        return jsonify({"error": "That file could not be read as an image. Please upload a JPG, PNG or WebP picture."}), 400

    if mode == "stretch":
        result = picture.resize((width, height), Image.LANCZOS)
    elif mode == "crop":
        result = ImageOps.fit(picture, (width, height), Image.LANCZOS, centering=(0.5, 0.5))
    else:
        inner = picture.copy()
        inner.thumbnail((width, height), Image.LANCZOS)
        result = Image.new("RGB", (width, height), (255, 255, 255))
        result.paste(inner, ((width - inner.width) // 2, (height - inner.height) // 2))

    if max_kb:
        data = _best_quality_under(result, max_kb * 1024)
        if data is None:
            return jsonify({"error": "We could not get a %d x %d picture under %d KB. "
                                     "Try a higher KB limit or smaller pixel sizes." % (width, height, max_kb)}), 400
    else:
        data = _encode(result, 92)

    try:
        Image.open(io.BytesIO(data)).verify()
    except Exception:
        return _error_response(OUTPUT_CHECK_MESSAGE, 500)

    return send_file(io.BytesIO(data), mimetype="image/jpeg", as_attachment=True,
                     download_name="image_%dx%d.jpg" % (width, height))


@app.route("/jpg-to-pdf", methods=["POST"])
def jpg_to_pdf():

    files = [f for f in request.files.getlist("images") if f and f.filename]

    if len(files) == 0:
        return "Please select images.", 400

    job = new_job()
    image_paths = []

    for i, file in enumerate(files):

        path = os.path.join(job, f"image_{i}")

        file.save(path)

        image_paths.append(path)

    output = os.path.join(job, "images.pdf")

    try:
        images_to_pdf(image_paths, output)
    except Exception:
        shutil.rmtree(job, ignore_errors=True)
        return (
            "One of the files could not be read as an image. "
            "Please upload JPG, PNG or WebP pictures.",
            400,
        )

    return send_and_cleanup(job, output, "images.pdf")

@app.route("/pdf-to-jpg", methods=["POST"])
def pdf_to_jpg():

    pdf = request.files.get("pdf")

    if not pdf or pdf.filename == "":
        return "Please select a PDF.", 400

    job = new_job()
    input_pdf = os.path.join(job, "input.pdf")

    pdf.save(input_pdf)

    try:
        zip_file = pdf_to_images(input_pdf, job)
    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Could not convert this PDF: {html.escape(str(e))}", 500

    return send_and_cleanup(job, zip_file, "pdf_pages.zip")

@app.route('/api/ocr', methods=['POST'])
def handle_ocr():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No image file uploaded'}), 400
            
        file = request.files['file']
        image_bytes = file.read()
        
        # Run OCR with line grouping and sorting
        grouped_lines = process_image_ocr(image_bytes)
        
        # Fixed: Standardized key to "lines"
        return jsonify({'success': True, 'lines': grouped_lines})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

import fitz  # PyMuPDF
import io
from flask import Flask, request, send_file, jsonify

@app.route('/remove-pages', methods=['POST'])
def remove_pages():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    pages_str = request.form.get('pages', '')

    if not pages_str.strip():
        return jsonify({"error": "No pages specified"}), 400

    try:
        doc = fitz.open(stream=file.read(), filetype="pdf")

        # Parse comma-separated pages & ranges (e.g., "1, 3, 5-7") and
        # reject numbers that do not exist instead of silently ignoring them.
        try:
            pages_to_remove = set(parse_page_list(pages_str, len(doc)))
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

        if len(pages_to_remove) >= len(doc):
            return jsonify({
                "error": "You can't remove every page. Leave at least one page in the PDF."
            }), 400

        # Delete in reverse order to keep indices stable
        for page_num in sorted(pages_to_remove, reverse=True):
            doc.delete_page(page_num)

        # Output to memory buffer
        output = io.BytesIO()
        doc.save(output)
        output.seek(0)

        return _send_pdf_checked(output, 'Pages_Removed.pdf')

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Rotate / crop / page numbers / watermark (pypdf + reportlab)
# ---------------------------------------------------------------------------
from pypdf import PdfReader as _PdfReader, PdfWriter as _PdfWriter


def _read_pdf_upload():
    """Returns (reader, None) or (None, (json, status)) for the simple tools below."""
    if 'file' not in request.files or not request.files['file'].filename:
        return None, (jsonify({"error": "No file uploaded"}), 400)
    try:
        reader = _PdfReader(io.BytesIO(request.files['file'].read()))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception:
                pass
            if reader.is_encrypted:
                return None, (jsonify({"error": "This PDF is password-protected. Unlock it first with the Unlock PDF tool."}), 400)
        if len(reader.pages) == 0:
            return None, (jsonify({"error": "This PDF has no pages."}), 400)
        return reader, None
    except Exception:
        return None, (jsonify({"error": "That file could not be read as a PDF."}), 400)


def _send_pdf(writer, name):
    out = io.BytesIO()
    writer.write(out)
    out.seek(0)
    return _send_pdf_checked(out, name)


def _overlay_page(width, height, draw):
    """Builds a one-page transparent PDF of the given size using reportlab."""
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(width, height))
    draw(c)
    c.showPage()
    c.save()
    buf.seek(0)
    return _PdfReader(buf).pages[0]


@app.route('/rotate-pdf-action', methods=['POST'])
def rotate_pdf_action():
    reader, err = _read_pdf_upload()
    if err:
        return err
    try:
        angle = int(request.form.get('angle', '90'))
    except ValueError:
        return jsonify({"error": "Choose a rotation angle."}), 400
    if angle not in (90, 180, 270):
        return jsonify({"error": "Choose 90, 180 or 270 degrees."}), 400
    total = len(reader.pages)
    pages_str = request.form.get('pages', '').strip()
    try:
        chosen = set(parse_page_list(pages_str, total)) if pages_str else set(range(total))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    writer = _PdfWriter()
    for i, page in enumerate(reader.pages):
        if i in chosen:
            page.rotate(angle)
        writer.add_page(page)
    return _send_pdf(writer, 'Rotated.pdf')


@app.route('/crop-pdf-action', methods=['POST'])
def crop_pdf_action():
    reader, err = _read_pdf_upload()
    if err:
        return err
    mm = 72 / 25.4
    try:
        left, right, top, bottom = [max(0.0, float(request.form.get(k, '0') or 0)) for k in ('left', 'right', 'top', 'bottom')]
    except ValueError:
        return jsonify({"error": "Margins must be numbers, in millimetres."}), 400
    if max(left, right, top, bottom) > 500:
        return jsonify({"error": "Those margins are too large."}), 400
    if not (left or right or top or bottom):
        return jsonify({"error": "Enter at least one margin to cut off."}), 400
    writer = _PdfWriter()
    for page in reader.pages:
        box = page.mediabox
        x0, y0, x1, y1 = float(box.left), float(box.bottom), float(box.right), float(box.top)
        nx0, ny0, nx1, ny1 = x0 + left * mm, y0 + bottom * mm, x1 - right * mm, y1 - top * mm
        if nx1 - nx0 < 20 or ny1 - ny0 < 20:
            return jsonify({"error": "Those margins would cut away the whole page. Try smaller values."}), 400
        for b in (page.mediabox, page.cropbox, page.trimbox, page.bleedbox, page.artbox):
            b.left, b.bottom, b.right, b.top = nx0, ny0, nx1, ny1
        writer.add_page(page)
    return _send_pdf(writer, 'Cropped.pdf')


@app.route('/page-numbers-action', methods=['POST'])
def page_numbers_action():
    reader, err = _read_pdf_upload()
    if err:
        return err
    position = request.form.get('position', 'bottom-center')
    style = request.form.get('style', 'plain')
    try:
        start = int(request.form.get('start', '1') or 1)
    except ValueError:
        return jsonify({"error": "The starting number must be a whole number."}), 400
    if position not in ('bottom-center', 'bottom-right', 'bottom-left', 'top-center', 'top-right', 'top-left'):
        position = 'bottom-center'
    total = len(reader.pages)
    writer = _PdfWriter()
    for i, page in enumerate(reader.pages):
        if page.get('/Rotate'):
            page.transfer_rotation_to_content()
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        x0, y0 = float(page.mediabox.left), float(page.mediabox.bottom)
        n = start + i
        text = f"Page {n} of {start + total - 1}" if style == 'page_of' else str(n)

        def draw(c, text=text, w=w, h=h):
            c.setFont("Helvetica", 11)
            c.setFillGray(0.2)
            margin = 28
            y = margin if position.startswith('bottom') else h - margin - 8
            if position.endswith('center'):
                c.drawCentredString(w / 2, y, text)
            elif position.endswith('right'):
                c.drawRightString(w - margin, y, text)
            else:
                c.drawString(margin, y, text)

        overlay = _overlay_page(w, h, draw)
        if x0 or y0:
            from pypdf import Transformation
            overlay.add_transformation(Transformation().translate(x0, y0))
        page.merge_page(overlay)
        writer.add_page(page)
    return _send_pdf(writer, 'With_Page_Numbers.pdf')


@app.route('/watermark-pdf-action', methods=['POST'])
def watermark_pdf_action():
    reader, err = _read_pdf_upload()
    if err:
        return err
    text = (request.form.get('text') or '').strip()
    if not text:
        return jsonify({"error": "Type the watermark text."}), 400
    if len(text) > 60:
        return jsonify({"error": "Keep the watermark text under 60 characters."}), 400
    try:
        text.encode('latin-1')
    except UnicodeEncodeError:
        return jsonify({"error": "Watermarks support English letters, numbers and common symbols only."}), 400
    layout = request.form.get('layout', 'diagonal')
    try:
        opacity = min(1.0, max(0.05, float(request.form.get('opacity', '0.25'))))
    except ValueError:
        opacity = 0.25
    writer = _PdfWriter()
    for page in reader.pages:
        if page.get('/Rotate'):
            page.transfer_rotation_to_content()
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        x0, y0 = float(page.mediabox.left), float(page.mediabox.bottom)

        def draw(c, w=w, h=h):
            from reportlab.pdfbase.pdfmetrics import stringWidth
            size = 60
            width_at_60 = stringWidth(text, "Helvetica-Bold", size) or 1
            size = max(12, min(90, size * (w * (0.7 if layout == 'diagonal' else 0.8)) / width_at_60))
            c.saveState()
            c.setFillGray(0.5)
            c.setFillAlpha(opacity)
            c.setFont("Helvetica-Bold", size)
            c.translate(w / 2, h / 2)
            if layout == 'diagonal':
                c.rotate(45)
            c.drawCentredString(0, -size / 3, text)
            c.restoreState()

        overlay = _overlay_page(w, h, draw)
        if x0 or y0:
            from pypdf import Transformation
            overlay.add_transformation(Transformation().translate(x0, y0))
        page.merge_page(overlay)
        writer.add_page(page)
    return _send_pdf(writer, 'Watermarked.pdf')


@app.route('/rearrange-pages', methods=['POST'])
def rearrange_pages():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    order_str = request.form.get('order', '')

    if not order_str.strip():
        return jsonify({"error": "No page order specified"}), 400

    try:
        doc = fitz.open(stream=file.read(), filetype="pdf")

        # Parse the new order (e.g. "3,1,2,4-6"); a range like 5-3 means 5,4,3.
        try:
            new_page_order = parse_page_list(order_str, len(doc), allow_reverse=True)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

        # Create new PDF with reordered pages
        new_doc = fitz.open()
        for p in new_page_order:
            new_doc.insert_pdf(doc, from_page=p, to_page=p)

        output = io.BytesIO()
        new_doc.save(output)
        output.seek(0)

        return _send_pdf_checked(output, 'Rearranged_Document.pdf')

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Office / HTML <-> PDF conversions
# ---------------------------------------------------------------------------

@app.route("/word-to-pdf-page")
def word_to_pdf_page():
    return render_template(
        "generic-convert.html",
        title="Word to PDF",
        description="Convert a .docx or .doc file into a PDF.",
        action="/word-to-pdf",
        accept=".doc,.docx",
        button_text="Convert to PDF",
        note="Requires LibreOffice to be installed on the server running this app.",
    )


def _convert_office_upload(missing_msg, error_label, in_exts, default_in_ext,
                           target_format, infilter=None, pdfa=False):
    """Shared by every LibreOffice-based conversion route."""
    file = request.files.get("file")
    if not file or file.filename == "":
        return missing_msg, 400

    # Each request gets its own folders, so two people converting files that
    # happen to share a name can never overwrite each other.
    job = new_job()
    in_dir = os.path.join(job, "in")
    out_dir = os.path.join(job, "out")
    os.makedirs(in_dir)
    os.makedirs(out_dir)

    ext = safe_ext(file.filename, in_exts, default_in_ext)
    input_path = os.path.join(in_dir, "input" + ext)
    file.save(input_path)

    try:
        if pdfa:
            output_path = convert_pdf_to_pdfa(input_path, out_dir)
        else:
            output_path = convert_with_libreoffice(
                input_path, out_dir, target_format, infilter=infilter
            )

        name = download_name_for(file.filename, "." + target_format, "converted")
        return send_and_cleanup(job, output_path, name)

    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Error converting {error_label}: {html.escape(str(e))}", 500


@app.route("/word-to-pdf", methods=["POST"])
def word_to_pdf():
    return _convert_office_upload(
        "Please select a Word file.", "Word to PDF",
        {".doc", ".docx", ".odt", ".rtf"}, ".docx", "pdf",
    )

@app.route("/ppt-to-pdf-page")
def ppt_to_pdf_page():
    return render_template(
        "generic-convert.html",
        title="PowerPoint to PDF",
        description="Convert a .pptx or .ppt file into a PDF.",
        action="/ppt-to-pdf",
        accept=".ppt,.pptx",
        button_text="Convert to PDF",
        note="Requires LibreOffice to be installed on the server running this app.",
    )


@app.route("/ppt-to-pdf", methods=["POST"])
def ppt_to_pdf():
    return _convert_office_upload(
        "Please select a PowerPoint file.", "PowerPoint to PDF",
        {".ppt", ".pptx", ".odp"}, ".pptx", "pdf",
    )

@app.route("/excel-to-pdf-page")
def excel_to_pdf_page():
    return render_template(
        "generic-convert.html",
        title="Excel to PDF",
        description="Convert a .xlsx or .xls file into a PDF.",
        action="/excel-to-pdf",
        accept=".xls,.xlsx",
        button_text="Convert to PDF",
        note="Requires LibreOffice to be installed on the server running this app.",
    )


@app.route("/excel-to-pdf", methods=["POST"])
def excel_to_pdf():
    return _convert_office_upload(
        "Please select an Excel file.", "Excel to PDF",
        {".xls", ".xlsx", ".ods", ".csv"}, ".xlsx", "pdf",
    )

@app.route("/html-to-pdf-page")
def html_to_pdf_page():
    return render_template(
        "generic-convert.html",
        title="HTML to PDF",
        description="Convert an .html file into a PDF.",
        action="/html-to-pdf",
        accept=".html,.htm",
        button_text="Convert to PDF",
        note="Requires LibreOffice to be installed on the server running this app.",
    )


@app.route("/html-to-pdf", methods=["POST"])
def html_to_pdf():
    return _convert_office_upload(
        "Please select an HTML file.", "HTML to PDF",
        {".html", ".htm"}, ".html", "pdf",
    )

@app.route("/pdf-to-word-page")
def pdf_to_word_page():
    return render_template(
        "generic-convert.html",
        title="PDF to Word",
        description="Convert a PDF into an editable .docx file.",
        action="/pdf-to-word",
        accept=".pdf",
        button_text="Convert to Word",
        note=None,
    )


@app.route("/pdf-to-word", methods=["POST"])
def pdf_to_word():
    file = request.files.get("file")
    if not file or file.filename == "":
        return "Please select a PDF file.", 400

    job = new_job()
    input_path = os.path.join(job, "input.pdf")
    file.save(input_path)

    try:
        output_path = os.path.join(job, "converted.docx")
        convert_pdf_to_word(input_path, output_path)
        return send_and_cleanup(job, output_path, "converted.docx")
    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Error converting PDF to Word: {html.escape(str(e))}", 500

@app.route("/pdf-to-ppt-page")
def pdf_to_ppt_page():
    return render_template(
        "generic-convert.html",
        title="PDF to PowerPoint",
        description="Convert a PDF into a .pptx file, one slide per page.",
        action="/pdf-to-ppt",
        accept=".pdf",
        button_text="Convert to PowerPoint",
        note=(
            "This conversion is inherently rough (true even on iLovePDF/Adobe): each "
            "page becomes an image on a slide rather than editable text/shapes, "
            "since PDFs don't store slide layout information. Requires LibreOffice."
        ),
    )


@app.route("/pdf-to-ppt", methods=["POST"])
def pdf_to_ppt():
    return _convert_office_upload(
        "Please select a PDF file.", "PDF to PowerPoint",
        {".pdf"}, ".pdf", "pptx", infilter="impress_pdf_import",
    )

@app.route("/pdf-to-excel-page")
def pdf_to_excel_page():
    return render_template(
        "generic-convert.html",
        title="PDF to Excel",
        description="Extract tables from a PDF into an .xlsx file.",
        action="/pdf-to-excel",
        accept=".pdf",
        button_text="Convert to Excel",
        note="Works best on PDFs with real tables. Scanned/image-only PDFs need OCR first and won't extract cleanly.",
    )


@app.route("/pdf-to-excel", methods=["POST"])
def pdf_to_excel():
    file = request.files.get("file")
    if not file or file.filename == "":
        return "Please select a PDF file.", 400

    job = new_job()
    input_path = os.path.join(job, "input.pdf")
    file.save(input_path)

    try:
        output_path = os.path.join(job, "converted.xlsx")
        convert_pdf_to_excel(input_path, output_path)
        return send_and_cleanup(job, output_path, "converted.xlsx")
    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Error converting PDF to Excel: {html.escape(str(e))}", 500

@app.route("/pdf-to-pdfa-page")
def pdf_to_pdfa_page():
    return render_template(
        "generic-convert.html",
        title="PDF to PDF/A",
        description="Convert a PDF into the PDF/A archival format.",
        action="/pdf-to-pdfa",
        accept=".pdf",
        button_text="Convert to PDF/A",
        note=(
            "This is a best-effort conversion via LibreOffice, not a guarantee of full "
            "PDF/A compliance for every document — complex layouts may shift slightly."
        ),
    )


@app.route("/pdf-to-pdfa", methods=["POST"])
def pdf_to_pdfa():
    return _convert_office_upload(
        "Please select a PDF file.", "PDF to PDF/A",
        {".pdf"}, ".pdf", "pdf", pdfa=True,
    )

@app.route('/protect-pdf', methods=['POST'])
def protect_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    password = request.form.get('password', '')

    if not password:
        return jsonify({"error": "Password cannot be empty"}), 400

    try:
        doc = fitz.open(stream=file.read(), filetype="pdf")
        output = io.BytesIO()

        # Save with user/owner encryption
        doc.save(
            output,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=password,
            owner_pw=password
        )
        output.seek(0)

        return _send_pdf_checked(output, 'Protected_Document.pdf')

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Backend: Unlock PDF (Remove Password)
@app.route('/unlock-pdf', methods=['POST'])
def unlock_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    password = request.form.get('password', '')

    try:
        doc = fitz.open(stream=file.read(), filetype="pdf")

        if doc.is_encrypted:
            authenticated = doc.authenticate(password)
            if not authenticated:
                return jsonify({"error": "Incorrect password. Failed to unlock PDF."}), 400

        # Save clean copy without encryption
        output = io.BytesIO()
        doc.save(output)
        output.seek(0)

        return _send_pdf_checked(output, 'Unlocked_Document.pdf')

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/sign-fill', methods=['POST'])
def sign_fill():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    page_num = int(request.form.get('page_num', 1)) - 1
    sig_data_url = request.form.get('signature_img', '')
    
    # Get relative dragged coordinates from frontend
    x = float(request.form.get('x', 0))
    y = float(request.form.get('y', 0))
    width = float(request.form.get('width', 150))
    height = float(request.form.get('height', 60))

    try:
        doc = fitz.open(stream=file.read(), filetype="pdf")

        if page_num < 0 or page_num >= len(doc):
            return jsonify({"error": "Page number out of bounds."}), 400

        page = doc[page_num]

        # Insert decoded PNG signature at the user's placed box coordinates: Rect(x0, y0, x1, y1)
        if sig_data_url and "data:image/png;base64," in sig_data_url:
            img_data = base64.b64decode(sig_data_url.split(",")[1])
            rect = fitz.Rect(x, y, x + width, y + height)
            page.insert_image(rect, stream=img_data)

        output = io.BytesIO()
        doc.save(output)
        output.seek(0)

        return _send_pdf_checked(output, 'Signed_Document.pdf')

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/redact-pdf', methods=['POST'])
def redact_pdf():
    file = request.files.get('file')
    redactions_json = request.form.get('redactions')

    if not file or file.filename == '':
        return "Please select a PDF file.", 400

    if not redactions_json:
        return "Please mark at least one area to redact.", 400

    try:
        redactions = json.loads(redactions_json)
    except Exception:
        return "Invalid redaction data.", 400

    if not redactions:
        return "Please mark at least one area to redact.", 400

    job = new_job()
    input_path = os.path.join(job, "input.pdf")
    file.save(input_path)

    try:
        doc = fitz.open(input_path)

        # Mark every rectangle first, then apply per page. add_redact_annot
        # only stages the redaction; apply_redactions() is what actually
        # strips the underlying text/image data - a real, permanent
        # removal, not just drawing a box on top like the Editor's Whiteout.
        touched_pages = set()
        for r in redactions:
            page_index = int(r.get("page", -1))
            if page_index < 0 or page_index >= len(doc):
                continue

            page = doc[page_index]
            rect = fitz.Rect(
                float(r["x"]),
                float(r["y"]),
                float(r["x"]) + float(r["width"]),
                float(r["y"]) + float(r["height"]),
            )
            page.add_redact_annot(rect, fill=(0, 0, 0))
            touched_pages.add(page_index)

        for page_index in touched_pages:
            doc[page_index].apply_redactions()

        output_path = os.path.join(job, "redacted.pdf")
        doc.save(output_path)
        doc.close()

        return send_and_cleanup(job, output_path, "redacted.pdf")

    except Exception as e:
        shutil.rmtree(job, ignore_errors=True)
        return f"Error redacting PDF: {html.escape(str(e))}", 500


# ---------------------------------------------------------------------------
# Landing pages: one clean URL per tool, a tools hub, sitemap.xml and
# robots.txt. All the content lives in tools_data.py.
# ---------------------------------------------------------------------------

@app.context_processor
def inject_site():
    import i18n_tools, i18n_data
    # Footer language links: stay on the page the visitor is on when that page
    # has a Hindi/Hinglish version, otherwise fall back to Compress PDF.
    localizable = set(i18n_data.SIZE_SLUGS.values()) | {
        tools_data._BY_KEY[k]["slug"] for k in i18n_tools.TOOLS_I18N["hi"]}
    parts = [p for p in request.path.split("/") if p]
    prefixes = {l["prefix"] for l in i18n_data.LOCALES.values()}
    if parts and parts[0] in prefixes:
        parts = parts[1:]
    slug = parts[0] if len(parts) == 1 and parts[0] in localizable else "compress-pdf"
    return {"site_url": tools_data.SITE_URL, "contact_email": tools_data.CONTACT_EMAIL,
            "localized_keys": set(i18n_tools.TOOLS_I18N["hi"]),
            "footer_lang_slug": slug,
            "cf_beacon_token": CF_BEACON_TOKEN,
            "ai_enabled": _ai_assistant.enabled()}


def _make_tool_view(tool):
    def view():
        context = dict(tool.get("context", {}))
        return render_template(
            tool["template"],
            tool=tools_data.prepare_tool(tool),
            seo=tools_data.seo_for_tool(tool),
            **context,
        )

    view.__name__ = "tool_view_" + tool["key"].replace("-", "_")
    return view


for _tool in tools_data.TOOLS:
    app.add_url_rule(
        "/" + _tool["slug"],
        endpoint="tool_" + _tool["key"].replace("-", "_"),
        view_func=_make_tool_view(_tool),
        methods=["GET"],
        strict_slashes=False,
    )


def _make_size_view(kb):
    def view():
        tool = tools_data.size_page_tool(kb)
        return render_template(
            "compress.html",
            tool=tools_data.prepare_tool(tool),
            seo=tools_data.seo_for_tool(tool),
            preset_kb=kb,
            size_page=tools_data.SIZE_PAGES[kb],
        )

    view.__name__ = "compress_to_%dkb" % kb
    return view


for _kb, _page in tools_data.SIZE_PAGES.items():
    app.add_url_rule(
        "/" + _page["slug"],
        endpoint="compress_to_%dkb" % _kb,
        view_func=_make_size_view(_kb),
        methods=["GET"],
        strict_slashes=False,
    )


def _make_image_size_view(kb):
    def view():
        tool = tools_data.image_size_page_tool(kb)
        return render_template(
            "image_compress.html",
            tool=tools_data.prepare_tool(tool),
            seo=tools_data.seo_for_tool(tool),
            preset_kb=kb,
            size_page=tools_data.IMAGE_SIZE_PAGES[kb],
        )

    view.__name__ = "compress_image_to_%dkb" % kb
    return view


for _kb, _page in tools_data.IMAGE_SIZE_PAGES.items():
    app.add_url_rule(
        "/" + _page["slug"],
        endpoint="compress_image_to_%dkb" % _kb,
        view_func=_make_image_size_view(_kb),
        methods=["GET"],
        strict_slashes=False,
    )


def _make_localized_view(locale_key, which):
    def view():
        import i18n_data
        loc = i18n_data.LOCALES[locale_key]
        tool = tools_data.localized_compress_tool(locale_key, which)
        page = loc["pages"][which]
        prepared = tools_data.prepare_tool(tool)
        prepared["faq_all"] = tool["faq"]
        size_kb = which if which != "main" else None
        size_info = {
            "tagline": page["tagline"],
            "label": ("%d KB" % size_kb) if size_kb else "",
            "intro": page["intro"],
            "tips_title": page["tips_title"],
            "tips": page["tips"],
        }
        return render_template(
            "compress.html",
            tool=prepared,
            seo=tools_data.seo_for_localized_compress(tool, locale_key, which),
            preset_kb=size_kb,
            size_page=size_info,
            loc={"lang": loc["lang"], "ui": loc["ui"], "key": locale_key},
            lang_links=[
                ("English", "/" + i18n_data.SIZE_SLUGS[which], "en"),
                ("हिन्दी", "/hi/" + i18n_data.SIZE_SLUGS[which], "hi"),
                ("Hinglish", "/hinglish/" + i18n_data.SIZE_SLUGS[which], "hi-Latn"),
            ],
        )

    view.__name__ = "compress_%s_%s" % (locale_key, which)
    return view


def _make_localized_tool_view(locale_key, key):
    def view():
        import i18n_data
        loc = i18n_data.LOCALES[locale_key]
        tool = tools_data.localized_tool(locale_key, key)
        prepared = tools_data.prepare_tool(tool)
        prepared["faq_all"] = tool["faq"]
        context = dict(tools_data._BY_KEY[key].get("context", {}))
        if key == "pdf-to-word":          # generic-convert.html takes its words from the context
            t = tool["t"]
            context.update({"title": tool["h1"], "description": t["desc"], "button_text": t["button"]})
        return render_template(
            tool["template"],
            tool=prepared,
            seo=tools_data.seo_for_localized_tool(tool),
            loc={"lang": loc["lang"], "ui": loc["ui"], "key": locale_key},
            **context,
        )

    view.__name__ = "tool_%s_%s" % (locale_key, key.replace("-", "_"))
    return view


def _register_localized_pages():
    import i18n_tools
    for locale_key, tools_map in i18n_tools.TOOLS_I18N.items():
        prefix = __import__("i18n_data").LOCALES[locale_key]["prefix"]
        for key in tools_map:
            slug = tools_data._BY_KEY[key]["slug"]
            app.add_url_rule(
                "/%s/%s" % (prefix, slug),
                endpoint="tool_%s_%s" % (locale_key, key.replace("-", "_")),
                view_func=_make_localized_tool_view(locale_key, key),
                methods=["GET"],
                strict_slashes=False,
            )
    _register_localized_compress_pages()


def _register_localized_compress_pages():
    import i18n_data
    for locale_key, loc in i18n_data.LOCALES.items():
        for which, slug in i18n_data.SIZE_SLUGS.items():
            app.add_url_rule(
                "/%s/%s" % (loc["prefix"], slug),
                endpoint="compress_%s_%s" % (locale_key, which),
                view_func=_make_localized_view(locale_key, which),
                methods=["GET"],
                strict_slashes=False,
            )


_register_localized_pages()


@app.route("/tools", strict_slashes=False)
def tools_hub():
    return render_template(
        "tools_hub.html",
        seo=tools_data.seo_for_hub(),
        categories=tools_data.tools_by_category(),
    )


@app.errorhandler(404)
def _not_found(_e):
    return render_template("404.html"), 404


@app.route("/<page>", strict_slashes=False)
def legal_page(page):
    if page not in tools_data.LEGAL_PAGES:
        abort(404)
    return render_template(
        "legal.html",
        page=page,
        heading=tools_data.LEGAL_PAGES[page][0],
        seo=tools_data.seo_for_legal(page),
        contact_email=tools_data.CONTACT_EMAIL,
        updated=tools_data.LEGAL_UPDATED,
    )


def _sitemap_paths():
    paths = ["/", "/tools"] + [tools_data.tool_url(t) for t in tools_data.TOOLS] + ["/" + v["slug"] for v in tools_data.SIZE_PAGES.values()] + ["/" + v["slug"] for v in tools_data.IMAGE_SIZE_PAGES.values()] + ["/" + k for k in tools_data.LEGAL_PAGES]
    import i18n_data
    paths += ["/%s/%s" % (l["prefix"], sl) for l in i18n_data.LOCALES.values() for sl in i18n_data.SIZE_SLUGS.values()]
    import i18n_tools
    paths += ["/%s/%s" % (i18n_data.LOCALES[lk]["prefix"], tools_data._BY_KEY[k]["slug"]) for lk, m in i18n_tools.TOOLS_I18N.items() for k in m]
    return paths


@app.route("/sitemap.xml")
def sitemap():
    paths = _sitemap_paths()
    urls = "".join(f"  <url><loc>{tools_data.canonical(p)}</loc></url>\n" for p in paths)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls
        + "</urlset>\n"
    )
    return Response(xml, mimetype="application/xml")


# ---------------------------------------------------------------------------
# IndexNow: tells Bing / Yandex (and other IndexNow engines) that pages are
# new or changed, so they do not have to wait for their crawlers.
# The key is public by design: the engines fetch /<key>.txt to confirm that
# the site owner sent the ping.
# ---------------------------------------------------------------------------
INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY", "8c0a58bd60ac730b736fedfc2f323b46")
# Secret that protects the /indexnow-ping URL. If it is not set the ping URL
# is switched off (404).
INDEXNOW_PING_TOKEN = os.environ.get("INDEXNOW_PING_TOKEN", "")
# Optional Cloudflare Web Analytics token. Empty = no analytics script.
CF_BEACON_TOKEN = os.environ.get("CF_BEACON_TOKEN", "").strip()


@app.route("/<keyfile>.txt")
def indexnow_key_file(keyfile):
    if keyfile != INDEXNOW_KEY:
        abort(404)
    return Response(INDEXNOW_KEY, mimetype="text/plain")


@app.route("/indexnow-ping")
def indexnow_ping():
    import hmac
    import urllib.request
    import urllib.error
    token = request.args.get("token", "")
    if not INDEXNOW_PING_TOKEN or not hmac.compare_digest(token, INDEXNOW_PING_TOKEN):
        abort(404)
    host = urlparse(tools_data.SITE_URL).netloc
    only = [u.strip() for u in request.args.get("urls", "").split(",") if u.strip()]
    paths = only or _sitemap_paths()
    url_list = [tools_data.canonical(p) for p in paths][:10000]
    payload = json.dumps({
        "host": host,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{tools_data.SITE_URL}/{INDEXNOW_KEY}.txt",
        "urlList": url_list,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/IndexNow", data=payload, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # network problem
        return Response(f"Could not reach IndexNow: {e}", status=502, mimetype="text/plain")
    note = {200: "OK, accepted", 202: "OK, accepted (key check pending)",
            400: "Bad request", 403: "Key not found at keyLocation",
            422: "URLs do not belong to this host", 429: "Too many requests, try later"}.get(code, "")
    return Response(f"IndexNow answered {code} {note}. Sent {len(url_list)} URLs.\n",
                    mimetype="text/plain")


@app.route("/google96425e80cab8fec7.html")
def google_verification_file():
    # Serves Google Search Console's HTML-file verification at the site root
    # (the copy under /static/ is not at the root, so Google can't use it).
    return Response(
        "google-site-verification: google96425e80cab8fec7.html",
        mimetype="text/html",
    )


@app.route("/robots.txt")
def robots():
    body = f"""User-agent: *
Allow: /
Disallow: /api/

Sitemap: {tools_data.SITE_URL}/sitemap.xml"""
    return Response(body, mimetype="text/plain")


# The old "-page" URLs are permanently redirected to the new clean ones so
# existing links and bookmarks keep working.
LEGACY_PAGE_REDIRECTS = {
    "/merge-page": "/merge-pdf",
    "/split-page": "/split-pdf",
    "/compress-page": "/compress-pdf",
    "/image-compress-page": "/compress-image",
    "/jpg-to-pdf-page": "/jpg-to-pdf",
    "/pdf-to-jpg-page": "/pdf-to-jpg",
    "/remove-pages-page": "/remove-pdf-pages",
    "/rearrange-pages-page": "/rearrange-pdf-pages",
    "/protect-pdf-page": "/protect-pdf",
    "/unlock-pdf-page": "/unlock-pdf",
    "/sign-fill-page": "/sign-pdf",
    "/redact-pdf-page": "/redact-pdf",
    "/word-to-pdf-page": "/word-to-pdf",
    "/ppt-to-pdf-page": "/powerpoint-to-pdf",
    "/excel-to-pdf-page": "/excel-to-pdf",
    "/html-to-pdf-page": "/html-to-pdf",
    "/pdf-to-word-page": "/pdf-to-word",
    "/pdf-to-ppt-page": "/pdf-to-powerpoint",
    "/pdf-to-excel-page": "/pdf-to-excel",
    "/pdf-to-pdfa-page": "/pdf-to-pdfa",
}


@app.before_request
def redirect_legacy_pages():
    if request.method == "GET" and request.path in LEGACY_PAGE_REDIRECTS:
        return redirect(LEGACY_PAGE_REDIRECTS[request.path], code=301)


def _add_theme(response):
    """Adds the colour theme to every normal page."""
    if (response.status_code in (200, 404) and response.mimetype == "text/html"
            and not response.direct_passthrough
            and not request.path.startswith(("/static/", "/editor", "/sign-pdf"))):
        page = response.get_data(as_text=True)
        end = page.rfind("</body>")
        if end != -1:
            link = ('<link rel="stylesheet" href="/static/css/theme.css?v=2">'
                    '<div class="sky" aria-hidden="true">' + "<b></b>" * 6 + '</div>')
            response.set_data(page[:end] + link + page[end:])
    return response


app.after_request(_add_theme)


# ArziPilot questions (uses the same AI key as Mantri ji).
from pdf_tools import arzipilot as _arzipilot_ask
_arzipilot_ask.register(app, _client_ip)


# Mantri ji AI (beta). Keep this last: its after_request hook must run before gzip.
_ai_assistant.register(app, JOBS_FOLDER, OUTPUT_FOLDER, _client_ip)


if __name__ == "__main__":
    app.run(debug=True)
