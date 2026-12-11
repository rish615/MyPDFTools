# PDFJantaParty

Free online PDF tools that run in your browser. No sign-up, no watermark.

**Live site: [https://pdfjantaparty.in](https://pdfjantaparty.in)**

PDFJantaParty is a Flask web app with 22 tools for everyday PDF and image jobs: merging, compressing, converting, editing and signing. It is especially useful for exam forms and job portals that ask for a PDF or photo under a size limit, such as 100 KB or 50 KB.

## Tools

| Category | Tools |
|---|---|
| Organize | [Merge PDF](https://pdfjantaparty.in/merge-pdf) · [Split PDF](https://pdfjantaparty.in/split-pdf) · [Remove pages](https://pdfjantaparty.in/remove-pdf-pages) · [Rearrange pages](https://pdfjantaparty.in/rearrange-pdf-pages) |
| Compress | [Compress PDF to a target size](https://pdfjantaparty.in/compress-pdf) · [Compress image to a target size](https://pdfjantaparty.in/compress-image) |
| Convert to PDF | [JPG to PDF](https://pdfjantaparty.in/jpg-to-pdf) · [Word to PDF](https://pdfjantaparty.in/word-to-pdf) · [PowerPoint to PDF](https://pdfjantaparty.in/powerpoint-to-pdf) · [Excel to PDF](https://pdfjantaparty.in/excel-to-pdf) · [HTML to PDF](https://pdfjantaparty.in/html-to-pdf) |
| Convert from PDF | [PDF to JPG](https://pdfjantaparty.in/pdf-to-jpg) · [PDF to Word](https://pdfjantaparty.in/pdf-to-word) · [PDF to PowerPoint](https://pdfjantaparty.in/pdf-to-powerpoint) · [PDF to Excel](https://pdfjantaparty.in/pdf-to-excel) · [PDF to PDF/A](https://pdfjantaparty.in/pdf-to-pdfa) |
| Edit and sign | [Edit PDF](https://pdfjantaparty.in/edit-pdf) · [OCR PDF](https://pdfjantaparty.in/ocr-pdf) · [Sign PDF](https://pdfjantaparty.in/sign-pdf) |
| Security | [Redact PDF](https://pdfjantaparty.in/redact-pdf) · [Protect PDF](https://pdfjantaparty.in/protect-pdf) · [Unlock PDF](https://pdfjantaparty.in/unlock-pdf) |

Browse them all at [pdfjantaparty.onrender.com/tools](https://pdfjantaparty.in/tools).

## Tech stack

- Python and Flask, served with Gunicorn
- PyMuPDF, pypdf and pikepdf for PDF processing
- Pillow for images
- Tesseract (pytesseract) for OCR
- LibreOffice for Word, Excel and PowerPoint conversions
- Docker for deployment on Render

## Run locally

```bash
git clone <this repository's URL>
cd MyPDFTools
pip install -r requirements.txt
python -m flask --app app run
```

Then open http://127.0.0.1:5000.

The OCR tool needs Tesseract installed on your machine, and the Word, Excel and PowerPoint conversions need LibreOffice. The easiest way to get everything is Docker:

```bash
docker build -t pdfjantaparty .
docker run -p 10000:10000 pdfjantaparty
```

Then open http://localhost:10000.

## Deploy

The project includes a `Dockerfile` that installs the system dependencies. On Render, create a Web Service from this repository and choose the Docker runtime. If your site uses a different address, set the `SITE_URL` environment variable to it, and the sitemap and canonical links will follow.

## Feedback

Found a bug or want a new tool? Open an issue on this repository.
