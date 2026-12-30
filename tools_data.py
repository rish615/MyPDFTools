"""
Single source of truth for every tool: its URL, the template that holds the
tool itself, and all the landing-page content (steps, benefits, FAQ).

Adding or editing a tool's page means editing the entry below - the hub page,
homepage tiles, sitemap and structured data are all generated from this list.
"""

import json
import os

SITE_NAME = "PDFJantaParty"
SITE_URL = os.environ.get("SITE_URL", "https://pdfjantaparty.onrender.com").rstrip("/")
# Shown on the Contact and Privacy pages. Set the CONTACT_EMAIL environment variable on Render, or type it here.
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "pdfjantaparty@gmail.com").strip()
LEGAL_UPDATED = "4 December 2026"

CATEGORIES = [
    ("organize", "Organize PDF", "Combine, split and tidy up the pages of a PDF."),
    ("optimize", "Optimize", "Make PDFs and images smaller for forms, email and uploads."),
    ("to_pdf", "Convert to PDF", "Turn images, documents, spreadsheets and web pages into PDF."),
    ("from_pdf", "Convert from PDF", "Turn a PDF into images, Word, PowerPoint, Excel or PDF/A."),
    ("edit", "Edit & Sign", "Edit text, sign, fill forms and work with scanned pages."),
    ("security", "PDF Security", "Lock a PDF with a password, unlock one, or redact sensitive details."),
]

# How each kind of tool handles your file. Used for the "is it safe?" FAQ so
# the answer is accurate for each tool instead of one blanket claim.
PRIVACY_FAQ = {
    "server": (
        "Is it safe to upload my PDF?",
        "Your file is sent to our server over an encrypted (HTTPS) connection, processed to "
        "create your result, and returned to you. There is no account or sign-in, and your "
        "document is not used for anything else. If a file is highly confidential, you may "
        "prefer to process it on your own computer.",
    ),
    "browser": (
        "Is my PDF uploaded to your server?",
        "No. Your PDF is opened and processed in your own browser, so the file itself is not "
        "sent to our server.",
    ),
    "mixed": (
        "Is my PDF uploaded when I edit it?",
        "Opening, editing and saving all happen in your browser. The only time anything is sent "
        "to our server is when you run OCR on a scanned page - an image of that page is sent so "
        "its text can be read. Pages that already contain typed text are read directly in your "
        "browser and are not sent.",
    ),
}


def _convert_context(title, description, action, accept, button_text, note=None):
    return {
        "title": title,
        "description": description,
        "action": action,
        "accept": accept,
        "button_text": button_text,
        "note": note,
    }


TOOLS = [
    # ------------------------------------------------------------------ organize
    {
        "key": "merge", "slug": "merge-pdf", "template": "merge.html", "category": "organize",
        "icon": "📎", "name": "Merge PDF", "processing": "server",
        "short": "Combine multiple PDFs into one.",
        "meta_title": "Merge PDF Files Online - Combine PDFs Free | PDFJantaParty",
        "meta_description": "Combine two or more PDF files into one document online. Free, with no sign-up and no watermark. Select your files, merge, and download.",
        "tagline": "Combine several PDF files into one document in a few clicks.",
        "howto": "How to merge PDF files online",
        "steps": [
            ("Select your PDFs", "Choose two or more PDF files from your computer or phone."),
            ("Check the order", "Files are merged in the order shown in the list on the page."),
            ("Merge and download", "Click the merge button and download your combined PDF."),
        ],
        "benefits": [
            ("Free to use", "No account, no sign-up and no watermark on your merged file."),
            ("Pages stay untouched", "Pages are copied across as they are, so text and images are not re-compressed."),
            ("Nothing to install", "Works in your browser on a phone, tablet or computer."),
        ],
        "faq": [
            ("How do I combine PDF files into one?", "Select two or more PDFs, click the merge button, and download the combined file."),
            ('How do I merge marksheets into one PDF?', 'Save each marksheet as a PDF, select them all here, check the order, and click the merge button. If your marksheets are photos, use JPG to PDF instead.'),
            ("In what order are the files merged?", "In the order they appear in the list on the page after you select them."),
            ("Does merging reduce quality?", "No. Pages are copied across as they are, so text and images are not re-compressed. If the merged file is too large to upload somewhere, use Compress PDF afterwards."),
        ],
        "related": ["split", "compress", "rearrange", "remove"],
    },
    {
        "key": "split", "slug": "split-pdf", "template": "split.html", "category": "organize",
        "icon": "✂️", "name": "Split PDF", "processing": "server",
        "short": "Extract chosen pages into a new PDF.",
        "meta_title": "Split PDF - Extract Pages From a PDF Online | PDFJantaParty",
        "meta_description": "Extract the pages you need from a PDF. Enter page numbers or ranges like 1-3,7 and download them as a new PDF. Free, with no sign-up.",
        "tagline": "Pull specific pages or page ranges out of a PDF into a new file.",
        "howto": "How to extract pages from a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to take pages from."),
            ("Enter the pages you want", "Type page numbers or ranges, for example 5-6, 1,3,5 or 1-3,7-9."),
            ("Download the new PDF", "You get one new PDF that contains only the pages you listed."),
        ],
        "benefits": [
            ("Simple page ranges", "Mix single pages and ranges in one go, such as 1,4,8-10."),
            ("Original stays safe", "Your original file is not changed - you get a new PDF."),
            ("Free, no sign-up", "Use it as often as you like without creating an account."),
        ],
        "faq": [
            ("How do I extract pages from a PDF?", "Upload the PDF, type the pages you want (for example 2-4,9), and download the new file."),
            ("Can I split one PDF into several files?", "This tool creates one new PDF from the pages you list. To get several separate files, run it once for each group of pages."),
            ("Does it change my original file?", "No. Your original stays as it is and you receive a new PDF."),
        ],
        "related": ["merge", "remove", "rearrange", "compress"],
    },
    {
        "key": "remove", "slug": "remove-pdf-pages", "template": "remove_pages.html", "category": "organize",
        "icon": "🗑️", "name": "Remove PDF Pages", "processing": "server",
        "short": "Delete unwanted pages from a PDF.",
        "meta_title": "Remove Pages From PDF Online - Delete PDF Pages | PDFJantaParty",
        "meta_description": "Delete unwanted pages from a PDF online. Enter page numbers or ranges like 2,4 or 5-7 and download the cleaned PDF. Free, with no sign-up.",
        "tagline": "Delete the pages you don't need and keep the rest exactly as they are.",
        "howto": "How to delete pages from a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to clean up."),
            ("Enter the pages to delete", "Type page numbers or ranges, such as 2, 4 or 5-7."),
            ("Download the result", "Save the new PDF without those pages."),
        ],
        "benefits": [
            ("Remove many pages at once", "Combine single pages and ranges in one entry."),
            ("Other pages untouched", "The pages you keep are left exactly as they were."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I delete pages from a PDF?", "Upload your PDF, enter the page numbers to remove, and download the new file."),
            ("Can I remove several pages at once?", "Yes. Separate page numbers with commas and use a dash for ranges, such as 1, 3, 5-7."),
            ("Can I undo it?", "Your original file is not changed, so you can run the tool again with different pages if you removed the wrong ones."),
        ],
        "related": ["split", "rearrange", "merge", "compress"],
    },
    {
        "key": "rearrange", "slug": "rearrange-pdf-pages", "template": "rearrange_pages.html", "category": "organize",
        "icon": "🔄", "name": "Rearrange PDF Pages", "processing": "server",
        "short": "Reorder the pages of a PDF.",
        "meta_title": "Rearrange PDF Pages Online - Reorder PDF Pages | PDFJantaParty",
        "meta_description": "Reorder the pages of a PDF online. Type the new page order, such as 3,1,2,4-6, and download the rearranged PDF. Free, with no sign-up.",
        "tagline": "Put your PDF's pages in the order you want.",
        "howto": "How to reorder pages in a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF whose pages you want to reorder."),
            ("Type the new order", "Enter page numbers in the order you want them, for example 3, 1, 2, 4-6."),
            ("Download the result", "Save the rearranged PDF."),
        ],
        "benefits": [
            ("Full control of the order", "List pages in any order, including ranges."),
            ("Reverse or repeat pages", "A range like 6-4 reverses the order, and you can list a page twice."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I reorder pages in a PDF?", "Upload the PDF, type the new page order such as 3,1,2,4-6, and download the result."),
            ("What happens to pages I don't list?", "They are left out of the new file, so list every page you want to keep."),
            ("Can I reverse pages or repeat a page?", "Yes. A descending range like 6-4 gives pages 6, 5, 4, and you can list a page more than once to repeat it."),
        ],
        "related": ["remove", "merge", "split", "compress"],
    },
    # ------------------------------------------------------------------ optimize
    {
        "key": "compress", "slug": "compress-pdf", "template": "compress.html", "category": "optimize",
        "icon": "📉", "name": "Compress PDF", "processing": "server",
        "short": "Reduce a PDF to 20 KB, 50 KB, 100 KB or any size you need.",
        "meta_title": "Compress PDF to 100KB, 50KB or 20KB Online Free | PDFJantaParty",
        "meta_description": "Reduce a PDF to a target size such as 20 KB, 50 KB, 100 KB, 200 KB or 1 MB for exam forms, job portals and email. Free, with no sign-up.",
        "tagline": "Shrink a PDF to the size an exam portal, job form or email asks for.",
        "howto": "How to compress a PDF to a target size",
        "steps": [
            ("Upload your PDF", "Choose the PDF that is too large."),
            ("Pick a target size", "Choose a preset such as 20 KB (Exam Mode), 50 KB, 100 KB, 200 KB, 500 KB or 1 MB, or enter your own."),
            ("Compress and download", "Click compress, then download the smaller PDF."),
        ],
        "benefits": [
            ("Built for upload limits", "Pick the size a form asks for and the tool works toward it."),
            ("Exam Mode presets", "Quick choices for the small limits common on application portals."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I compress a PDF to 100 KB?", "Upload your PDF, choose 100 KB as the target size, click compress, and download the result."),
            ('Can I compress a PDF to 200 KB or 500 KB?', 'Yes. Choose 200 KB or 500 KB as the target size, or enter your own size in KB, then compress and download.'),
            ("What if the target size can't be reached?", "The result page tells you when the exact target could not be reached without damaging quality. Choose a slightly larger target and try again."),
            ("Will the text still be selectable after compression?", "If your PDF can be made smaller without changing its pages, text stays selectable. When more shrinking is needed, pages are converted to compressed images, so text may no longer be selectable."),
            ("What is the smallest target size I can choose?", "10 KB."),
        ],
        "related": ["compress-image", "merge", "split", "pdf-to-jpg"],
    },
    {
        "key": "compress-image", "slug": "compress-image", "template": "image_compress.html", "category": "optimize",
        "icon": "🖼️", "name": "Compress Image", "processing": "server",
        "short": "Reduce a photo or signature to a target size.",
        "meta_title": "Compress Image to 20KB, 50KB or 100KB Online Free | PDFJantaParty",
        "meta_description": "Reduce a JPG, PNG or WebP photo or signature image to a target size like 20 KB, 50 KB or 100 KB for application forms. Free, no sign-up.",
        "tagline": "Get a photo or signature image down to the size a form asks for.",
        "howto": "How to reduce an image to a target size",
        "steps": [
            ("Upload your image", "Choose a JPG, JPEG, PNG or WebP image."),
            ("Pick a target size", "Choose a preset in KB or enter your own."),
            ("Compress and download", "Download the smaller image."),
        ],
        "benefits": [
            ("Made for form uploads", "Aim for limits like 20 KB, 50 KB or 100 KB."),
            ("Works with common formats", "JPG, JPEG, PNG and WebP images are accepted."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I reduce an image to 50 KB?", "Upload your image, choose 50 KB as the target size, and download the result."),
            ('Can I reduce photo size to 15 KB, 30 KB or 40 KB?', 'Yes. Choose Custom as the target size and type the number of KB your form asks for.'),
            ('How do I reduce signature size?', 'Upload a picture of your signature, choose the size in KB your form asks for, such as 10 KB or 20 KB, and download the result. Cropping away empty space first helps.'),
            ("What format is the result?", "JPG. PNG and WebP images are converted to JPG, so any transparent areas become solid."),
            ("Why is my image smaller in pixels than before?", "The tool lowers the JPG quality first. If that is not enough to get at or below your target, it also shrinks the picture's dimensions step by step. For very small targets such as 10 KB or 20 KB, a large photo may end up noticeably smaller. Starting from a smaller image helps."),
        ],
        "related": ["compress", "jpg-to-pdf", "pdf-to-jpg", "merge"],
    },
    {
        "key": "resize-image", "slug": "resize-image", "template": "simple_tool.html", "category": "optimize",
        "icon": "📐", "name": "Resize Image", "processing": "server",
        "short": "Set a photo or signature to an exact width and height in pixels.",
        "meta_title": "Resize Photo or Signature to Exact Pixels Online Free | PDFJantaParty",
        "meta_description": "Resize a JPG, PNG or WebP photo or signature to an exact width and height in pixels, such as 200 x 230. Optionally keep it under a size in KB. Free, no sign-up.",
        "tagline": "Get a photo or signature to the exact pixel size a form asks for.",
        "howto": "How to resize an image to exact pixels",
        "steps": [
            ("Upload your picture", "Choose a JPG, JPEG, PNG or WebP image."),
            ("Enter the size", "Type the width and height in pixels, or tap one of the common sizes. Choose how the picture should fit."),
            ("Download the result", "Optionally set a size limit in KB, then save the new JPG."),
        ],
        "benefits": [
            ("Exact pixels", "The result is exactly the width and height you type."),
            ("Three ways to fit", "Fit inside with white edges, crop to fill, or stretch."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I resize a photo to 200 x 230 pixels?", "Upload the photo, type 200 for the width and 230 for the height, choose how it should fit, and download the result."),
            ('What is 3.5 x 4.5 cm in pixels?', 'At 300 DPI it is about 413 x 531 pixels. Tap the 413 x 531 px size to use it. If your form gives its own pixel size, use that instead.'),
            ("What is the difference between fit, crop and stretch?", "Fit keeps the whole picture and adds white edges if the shape is different. Crop fills the whole size and cuts off the edges. Stretch fills the whole size but can make the picture look squashed."),
            ("Can I also keep the file under a size in KB?", "Yes. Type a limit such as 50 in the KB box. The tool lowers the JPG quality to get under it without changing the pixel size. If that is not possible, it tells you."),
            ("What format is the result?", "A JPG. PNG and WebP pictures are converted to JPG, so any transparent areas become white."),
        ],
        "related": ["compress-image", "jpg-to-pdf", "compress", "pdf-to-jpg"],
        "context": {"form": {
            "endpoint": "/resize-image-action", "button": "Resize & Download", "download": "resized.jpg",
            "heading": "Resize Image", "intro": "Upload a photo or signature, type the pixel size your form asks for, and download the result.",
            "file_label": "Select a picture (JPG, PNG or WebP):", "accept": ".jpg,.jpeg,.png,.webp",
            "presets": [["200 x 230 px", {"width": 200, "height": 230}],
                        ["140 x 60 px", {"width": 140, "height": 60}],
                        ["413 x 531 px", {"width": 413, "height": 531}]],
            "fields": [
                {"name": "width", "label": "Width (pixels):", "type": "number", "default": 200, "min": 10, "max": 5000, "required": True},
                {"name": "height", "label": "Height (pixels):", "type": "number", "default": 230, "min": 10, "max": 5000, "required": True},
                {"name": "mode", "label": "How should it fit?", "type": "select", "default": "fit",
                 "options": [["fit", "Fit inside, add white edges (nothing is cut off)"],
                             ["crop", "Crop to fill (edges may be cut)"],
                             ["stretch", "Stretch (can look squashed)"]]},
                {"name": "max_kb", "label": "Keep under this size in KB (optional):", "type": "number", "placeholder": "Leave empty for no limit, or e.g. 50", "min": 5},
            ]}},
    },
    # ------------------------------------------------------------------ to PDF
    {
        "key": "jpg-to-pdf", "slug": "jpg-to-pdf", "template": "jpg_to_pdf.html", "category": "to_pdf",
        "icon": "🖼️", "name": "JPG to PDF", "processing": "server",
        "short": "Turn JPG and PNG images into one PDF.",
        "meta_title": "JPG to PDF Converter - Images to PDF Online Free | PDFJantaParty",
        "meta_description": "Convert JPG and PNG images into a single PDF online. Select one or more pictures, create the PDF and download it. Free, with no sign-up.",
        "tagline": "Turn one or many pictures into a single PDF document.",
        "howto": "How to convert JPG to PDF",
        "steps": [
            ("Select your images", "Choose one or more JPG, JPEG or PNG files."),
            ("Create the PDF", "Each image becomes one page of the PDF."),
            ("Download your PDF", "Save the finished document."),
        ],
        "benefits": [
            ("Many images, one PDF", "Combine photos or scans of a document into a single file."),
            ("Each page fits its image", "Pages are sized to match the picture."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Can I combine several images into one PDF?", "Yes. Select multiple images and each one becomes a page in the same PDF."),
            ("Which image formats work?", "JPG, JPEG and PNG."),
            ("The PDF is too big. What can I do?", "Use Compress PDF on the result to bring it down to the size you need."),
        ],
        "related": ["compress", "compress-image", "pdf-to-jpg", "merge"],
    },
    {
        "key": "word-to-pdf", "slug": "word-to-pdf", "template": "generic-convert.html", "category": "to_pdf",
        "icon": "📃", "name": "Word to PDF", "processing": "server",
        "short": "Convert a Word document to PDF.",
        "meta_title": "Word to PDF Converter - DOC and DOCX to PDF Free | PDFJantaParty",
        "meta_description": "Convert Word documents (.doc and .docx) to PDF online. Upload your document and download the PDF. Free, with no sign-up.",
        "tagline": "Turn a Word document into a PDF that looks the same on any device.",
        "howto": "How to convert Word to PDF",
        "steps": [
            ("Upload your document", "Choose a .doc or .docx file."),
            ("Convert", "Click the convert button."),
            ("Download the PDF", "Save the finished PDF."),
        ],
        "benefits": [
            ("DOC and DOCX supported", "Works with both older and current Word formats."),
            ("A fixed layout", "A PDF looks the same on any phone, computer or printer."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Which files can I convert?", "Word files ending in .doc or .docx."),
            ("Will my formatting stay the same?", "Most documents convert accurately, but complex layouts can shift slightly, and fonts that aren't available on our server are replaced with similar ones. Check the result before sending it."),
            ("Can I convert a Google Doc?", "Download it as a .docx file from Google Docs first, then upload that file here."),
        ],
        "related": ["pdf-to-word", "compress", "merge", "protect"],
        "context": _convert_context("Word to PDF", "Convert a .docx or .doc file into a PDF.", "/word-to-pdf", ".doc,.docx", "Convert to PDF"),
    },
    {
        "key": "ppt-to-pdf", "slug": "powerpoint-to-pdf", "template": "generic-convert.html", "category": "to_pdf",
        "icon": "📽️", "name": "PowerPoint to PDF", "processing": "server",
        "short": "Convert a presentation to PDF.",
        "meta_title": "PowerPoint to PDF Converter - PPT and PPTX to PDF | PDFJantaParty",
        "meta_description": "Convert PowerPoint presentations (.ppt and .pptx) to PDF online. Upload your slides and download the PDF. Free, with no sign-up.",
        "tagline": "Turn your slides into a PDF that is easy to share and print.",
        "howto": "How to convert PowerPoint to PDF",
        "steps": [
            ("Upload your presentation", "Choose a .ppt or .pptx file."),
            ("Convert", "Click the convert button."),
            ("Download the PDF", "Each slide becomes one page."),
        ],
        "benefits": [
            ("PPT and PPTX supported", "Works with older and current PowerPoint formats."),
            ("Easy to share", "A PDF opens on any device without PowerPoint."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Which files can I convert?", "PowerPoint files ending in .ppt or .pptx."),
            ("Are animations kept?", "No. A PDF is static, so animations and transitions are not included. Each slide becomes one page."),
            ("Will my slides look exactly the same?", "Most do, but unusual fonts or effects can change slightly. Check the result before sharing it."),
        ],
        "related": ["pdf-to-ppt", "compress", "merge", "protect"],
        "context": _convert_context("PowerPoint to PDF", "Convert a .pptx or .ppt file into a PDF.", "/ppt-to-pdf", ".ppt,.pptx", "Convert to PDF"),
    },
    {
        "key": "excel-to-pdf", "slug": "excel-to-pdf", "template": "generic-convert.html", "category": "to_pdf",
        "icon": "📊", "name": "Excel to PDF", "processing": "server",
        "short": "Convert a spreadsheet to PDF.",
        "meta_title": "Excel to PDF Converter - XLS and XLSX to PDF Free | PDFJantaParty",
        "meta_description": "Convert Excel spreadsheets (.xls and .xlsx) to PDF online. Upload your workbook and download the PDF. Free, with no sign-up.",
        "tagline": "Turn a spreadsheet into a PDF you can share or print.",
        "howto": "How to convert Excel to PDF",
        "steps": [
            ("Upload your spreadsheet", "Choose an .xls or .xlsx file."),
            ("Convert", "Click the convert button."),
            ("Download the PDF", "Save the finished PDF."),
        ],
        "benefits": [
            ("XLS and XLSX supported", "Works with older and current Excel formats."),
            ("Easy to share and print", "A PDF keeps your tables laid out the same way everywhere."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Which files can I convert?", "Excel files ending in .xls or .xlsx."),
            ("How are wide sheets handled?", "Very wide sheets can be split across several pages. Setting a print area and page width in Excel first gives the neatest result."),
            ("Will formulas still work?", "No. A PDF shows the values, not the formulas behind them."),
        ],
        "related": ["pdf-to-excel", "compress", "merge", "protect"],
        "context": _convert_context("Excel to PDF", "Convert a .xlsx or .xls file into a PDF.", "/excel-to-pdf", ".xls,.xlsx", "Convert to PDF"),
    },
    {
        "key": "html-to-pdf", "slug": "html-to-pdf", "template": "generic-convert.html", "category": "to_pdf",
        "icon": "🌐", "name": "HTML to PDF", "processing": "server",
        "short": "Convert an HTML file to PDF.",
        "meta_title": "HTML to PDF Converter - Convert HTML Files Online | PDFJantaParty",
        "meta_description": "Convert an HTML file to PDF online. Upload your .html file and download the PDF. Free, with no sign-up.",
        "tagline": "Turn an HTML file into a PDF document.",
        "howto": "How to convert HTML to PDF",
        "steps": [
            ("Upload your HTML file", "Choose a .html or .htm file."),
            ("Convert", "Click the convert button."),
            ("Download the PDF", "Save the finished PDF."),
        ],
        "benefits": [
            ("Straight from a file", "Upload the HTML file you already have."),
            ("A fixed layout", "A PDF looks the same on any device."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Can I convert a web page by its address?", "Not at the moment. Upload an .html file instead."),
            ("Why are images or styles missing?", "The tool converts the file you upload. Images and stylesheets that are only linked from other files or websites may not load, so a self-contained HTML file gives the best result."),
            ("Which files can I upload?", "Files ending in .html or .htm."),
        ],
        "related": ["word-to-pdf", "compress", "merge", "protect"],
        "context": _convert_context("HTML to PDF", "Convert an .html file into a PDF.", "/html-to-pdf", ".html,.htm", "Convert to PDF"),
    },
    # ---------------------------------------------------------------- from PDF
    {
        "key": "pdf-to-jpg", "slug": "pdf-to-jpg", "template": "pdf_to_jpg.html", "category": "from_pdf",
        "icon": "📷", "name": "PDF to JPG", "processing": "server",
        "short": "Turn every PDF page into a JPG image.",
        "meta_title": "PDF to JPG Converter - PDF Pages to Images | PDFJantaParty",
        "meta_description": "Convert each page of a PDF into a high-quality JPG image online. Download all pages as a ZIP file. Free, with no sign-up.",
        "tagline": "Save every page of a PDF as a sharp JPG image.",
        "howto": "How to convert PDF to JPG",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to turn into images."),
            ("Convert", "Each page is turned into its own JPG."),
            ("Download the ZIP", "All the images arrive together in one ZIP file."),
        ],
        "benefits": [
            ("High quality", "Pages are rendered at 200 DPI, which is sharp for reading and printing."),
            ("One image per page", "Named page_1.jpg, page_2.jpg and so on."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How many images will I get?", "One JPG for every page, delivered together in a ZIP file."),
            ("What resolution are the images?", "200 DPI."),
            ("Can I convert only some pages?", "Not directly. Use Split PDF to extract the pages you want first, then convert that file."),
        ],
        "related": ["jpg-to-pdf", "compress-image", "split", "compress"],
    },
    {
        "key": "pdf-to-word", "slug": "pdf-to-word", "template": "generic-convert.html", "category": "from_pdf",
        "icon": "📝", "name": "PDF to Word", "processing": "server",
        "short": "Convert a PDF to an editable Word file.",
        "meta_title": "PDF to Word Converter - PDF to DOCX Online Free | PDFJantaParty",
        "meta_description": "Convert a PDF into an editable Word (.docx) document online. Upload your PDF and download the Word file. Free, with no sign-up.",
        "tagline": "Turn a PDF into a Word document you can edit.",
        "howto": "How to convert PDF to Word",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to edit in Word."),
            ("Convert", "Click the convert button."),
            ("Download the Word file", "Open the .docx in Word or any compatible app."),
        ],
        "benefits": [
            ("Editable output", "Get a .docx you can change in Word."),
            ("Best on typed PDFs", "PDFs made from Word or Google Docs convert most cleanly."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Will it keep the original layout?", "It works best on PDFs that contain real text. Complex layouts and tables may need some tidying in Word afterwards."),
            ("Does it work on scanned PDFs?", "A scanned PDF is a picture of a page, so there is no text to convert and the result will mostly contain images. To work with scanned pages, use Edit PDF with OCR instead."),
            ("Which file do I get?", "A .docx file."),
        ],
        "related": ["word-to-pdf", "edit", "pdf-to-excel", "compress"],
        "context": _convert_context("PDF to Word", "Convert a PDF into an editable .docx file.", "/pdf-to-word", ".pdf", "Convert to Word"),
    },
    {
        "key": "pdf-to-ppt", "slug": "pdf-to-powerpoint", "template": "generic-convert.html", "category": "from_pdf",
        "icon": "📽️", "name": "PDF to PowerPoint", "processing": "server",
        "short": "Convert a PDF to PowerPoint slides.",
        "meta_title": "PDF to PowerPoint Converter - PDF to PPTX Online | PDFJantaParty",
        "meta_description": "Convert a PDF into a PowerPoint (.pptx) presentation online, one slide per page. Upload your PDF and download the slides. Free, no sign-up.",
        "tagline": "Turn each page of a PDF into a PowerPoint slide.",
        "howto": "How to convert PDF to PowerPoint",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want as slides."),
            ("Convert", "Click the convert button."),
            ("Download the .pptx", "Each PDF page becomes one slide."),
        ],
        "benefits": [
            ("One slide per page", "Your pages arrive as ready-made slides."),
            ("Text as text boxes", "Text is placed in separate boxes you can select and edit."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Can I edit the text in the slides?", "Text arrives in separate text boxes that you can edit, but PDFs don't store slide layouts, so fonts, spacing and positions often need adjusting."),
            ("Which file do I get?", "A .pptx file with one slide for every page of your PDF."),
            ("Does it work on scanned PDFs?", "A scanned PDF is a picture of a page, so there is no text to place in text boxes. The result is not suitable for editing."),
        ],
        "related": ["ppt-to-pdf", "pdf-to-word", "pdf-to-jpg", "compress"],
        "context": _convert_context("PDF to PowerPoint", "Convert a PDF into a .pptx file, one slide per page.", "/pdf-to-ppt", ".pdf", "Convert to PowerPoint",
                                    "Results vary: text arrives as separate editable text boxes, but fonts, spacing and positions often need adjusting."),
    },
    {
        "key": "pdf-to-excel", "slug": "pdf-to-excel", "template": "generic-convert.html", "category": "from_pdf",
        "icon": "📈", "name": "PDF to Excel", "processing": "server",
        "short": "Extract tables from a PDF into Excel.",
        "meta_title": "PDF to Excel Converter - PDF Tables to XLSX | PDFJantaParty",
        "meta_description": "Extract tables from a PDF into an Excel (.xlsx) file online. Upload your PDF and download the spreadsheet. Free, with no sign-up.",
        "tagline": "Pull the tables out of a PDF and into a spreadsheet.",
        "howto": "How to convert PDF to Excel",
        "steps": [
            ("Upload your PDF", "Choose a PDF that contains tables."),
            ("Convert", "Click the convert button."),
            ("Download the .xlsx", "Each table is placed in its own sheet."),
        ],
        "benefits": [
            ("Tables become sheets", "Each table gets its own sheet, named by page and table number."),
            ("A fallback for plain text", "If no table is found, the page text is placed in a sheet one line per row."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Does it work on scanned PDFs?", "No. It reads tables from PDFs that contain real text. A scanned page is a picture, so no table can be found."),
            ("What if my PDF has no tables?", "The text of each page is placed in a sheet instead, one line per row."),
            ("How are the tables arranged?", "Each table appears in its own sheet, named like Page1_Table1."),
        ],
        "related": ["excel-to-pdf", "pdf-to-word", "compress", "merge"],
        "context": _convert_context("PDF to Excel", "Extract tables from a PDF into an .xlsx file.", "/pdf-to-excel", ".pdf", "Convert to Excel",
                                    "Works best on PDFs with real tables. Scanned/image-only PDFs need OCR first and won't extract cleanly."),
    },
    {
        "key": "pdf-to-pdfa", "slug": "pdf-to-pdfa", "template": "generic-convert.html", "category": "from_pdf",
        "icon": "🗄️", "name": "PDF to PDF/A", "processing": "server",
        "short": "Convert a PDF to archival PDF/A.",
        "meta_title": "PDF to PDF/A Converter - Archival PDF Online | PDFJantaParty",
        "meta_description": "Convert a PDF into the PDF/A archival format online. Upload your PDF and download a PDF/A file. Free, with no sign-up.",
        "tagline": "Create an archival PDF/A version of your PDF.",
        "howto": "How to convert a PDF to PDF/A",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to archive."),
            ("Convert", "Click the convert button."),
            ("Download the PDF/A", "Save the archival version."),
        ],
        "benefits": [
            ("Made for long-term storage", "PDF/A is the standard format for documents kept for the long term."),
            ("PDF/A-1b output", "The file is marked as PDF/A-1b."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("What is PDF/A?", "An ISO standard version of PDF designed for long-term archiving, so a document looks the same years from now."),
            ("Is the result guaranteed to pass strict validators?", "This is a best-effort conversion. Some documents may not pass strict validation, and complex layouts or fonts can shift slightly. If you need certified compliance, check the file with a PDF/A validator."),
            ("Will my PDF look the same?", "Usually, but the file is rebuilt during conversion, so compare it with the original before relying on it."),
        ],
        "related": ["compress", "pdf-to-word", "protect", "merge"],
        "context": _convert_context("PDF to PDF/A", "Convert a PDF into the PDF/A archival format.", "/pdf-to-pdfa", ".pdf", "Convert to PDF/A",
                                    "This is a best-effort conversion, not a guarantee of full PDF/A compliance for every document - complex layouts may shift slightly."),
    },
    # ---------------------------------------------------------------- edit & sign
    {
        "key": "edit", "slug": "edit-pdf", "template": "landing.html", "category": "edit",
        "icon": "✏️", "name": "Edit PDF", "processing": "mixed",
        "short": "Edit text, annotate, and manage pages.",
        "meta_title": "Edit PDF Online Free - PDF Editor | PDFJantaParty",
        "meta_description": "Edit a PDF online: change text, add text and images, highlight, draw, whiteout, and rotate or reorder pages. Free, with no sign-up.",
        "h1": "Edit PDF Online",
        "tagline": "Change text, add notes and images, and manage pages - right in your browser.",
        "cta": {"label": "Open the PDF Editor", "href": "/editor", "note": "Free. No account needed."},
        "howto": "How to edit a PDF online",
        "steps": [
            ("Open your PDF", "Open the editor and choose the PDF you want to change."),
            ("Pick a tool", "Edit text, add text or images, highlight, draw, whiteout or manage pages."),
            ("Save your PDF", "Click Save PDF to download the edited file."),
        ],
        "benefits": [
            ("Edit typed text in place", "On PDFs that already contain text, lines are read directly so size and position match the original."),
            ("Scanned pages too", "Run OCR to turn scanned lines into editable text."),
            ("Mark up", "Highlight, underline, strike through, draw, add shapes and sticky notes."),
            ("Add and cover", "Add text, images and signatures, or whiteout something you want hidden."),
            ("Manage pages", "Rotate, delete, add and reorder pages, with undo and redo."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Can I edit the text in a PDF?", "Yes. In a PDF that contains typed text, double-click a line to change it. The new text keeps the original size and position, using the closest standard font."),
            ("Can I edit a scanned PDF?", "Yes, using OCR. Click Run OCR, then double-click a detected line to edit it. OCR accuracy depends on how clear the scan is, and busy table layouts may be easier to fix with Whiteout plus Add Text."),
            ("Will the edited text use the same font?", "The size and position match, but text is saved in the closest standard font (sans-serif, serif or monospace). Bold and special fonts are not preserved."),
            ("Any tips for the best results?", "Save before changing the zoom or rotating pages - redrawing the page clears text edits that you haven't saved yet."),
        ],
        "related": ["ocr", "sign", "redact", "compress"],
    },
    {
        "key": "ocr", "slug": "ocr-pdf", "template": "landing.html", "category": "edit",
        "icon": "🔤", "name": "OCR PDF", "processing": "mixed",
        "short": "Make scanned text editable with OCR.",
        "meta_title": "OCR PDF Online - Edit Text in Scanned PDFs | PDFJantaParty",
        "meta_description": "Turn text in scanned PDFs into editable lines with OCR, then correct it and save. English text. Free, with no sign-up.",
        "h1": "OCR PDF - Edit Text in Scanned PDFs",
        "tagline": "Read the text in a scanned PDF so you can correct it and save a new copy.",
        "cta": {"label": "Open the PDF Editor", "href": "/editor", "note": "Click Run OCR once your PDF is open."},
        "howto": "How to use OCR on a scanned PDF",
        "steps": [
            ("Open the scanned PDF", "Open the editor and choose your PDF."),
            ("Click Run OCR", "Every page is read and the text is split into editable lines."),
            ("Edit and save", "Double-click a line to change it, then click Save PDF."),
        ],
        "benefits": [
            ("Line-by-line editing", "Each detected line or column becomes its own editable box."),
            ("Typed pages are instant", "Pages that already contain text are read directly, with no OCR wait."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Which languages does OCR support?", "English text only at the moment."),
            ("Does this make the whole PDF searchable?", "No. OCR here lets you edit lines of text: your corrections are placed over the scan when you save. It does not add a hidden, searchable text layer to the whole document."),
            ("How long does OCR take?", "Pages that already contain typed text are instant. Scanned pages are processed one after another, so a long scan can take a few minutes."),
            ("How accurate is it?", "It depends on the scan. Clear, straight, high-contrast pages work best, and you can correct any mistakes when you edit the line."),
        ],
        "related": ["edit", "pdf-to-word", "compress", "sign"],
    },
    {
        "key": "sign", "slug": "sign-pdf", "template": "sign_fill.html", "category": "edit",
        "icon": "✍️", "name": "Sign & Fill PDF", "processing": "browser",
        "short": "Sign, add initials and fill forms.",
        "meta_title": "Sign PDF Online Free - Signature and Forms | PDFJantaParty",
        "meta_description": "Sign a PDF online: draw or upload your signature, add initials, fill text fields and checkboxes, then download. Free, with no sign-up.",
        "tagline": "Add your signature or initials and fill in forms without printing anything.",
        "howto": "How to sign a PDF online",
        "steps": [
            ("Open your PDF", "Choose the PDF you need to sign or fill."),
            ("Add your signature", "Draw it, upload an image of it, or type your initials, then drag it into place."),
            ("Fill in and save", "Complete the form fields or add your own, then click Save & Download."),
        ],
        "benefits": [
            ("Draw, upload or initial", "Create your signature the way that suits you."),
            ("Fill forms", "Fillable text fields and checkboxes already in the PDF are detected for you."),
            ("Stays in your browser", "The PDF is processed on your device and isn't uploaded to our server."),
        ],
        "faq": [
            ("Is this a legally valid signature?", "It places an image of your signature or initials on the PDF, which is how most everyday e-signatures work. It is not a certificate-based digital signature, and whether it is accepted depends on who asked for the document."),
            ("Can I fill in the form fields in my PDF?", "Yes. Text fields and checkboxes already in the PDF appear as fillable boxes, and you can add your own text fields and checkboxes. Radio buttons and dropdowns are not supported yet."),
            ("Can I place my signature on any page?", "Yes. Move between pages, then drag your signature or initials to where you want them."),
        ],
        "related": ["edit", "redact", "protect", "compress"],
    },
    # ------------------------------------------------------------------- security
    {
        "key": "redact", "slug": "redact-pdf", "template": "redact_pdf.html", "category": "security",
        "icon": "⬛", "name": "Redact PDF", "processing": "server",
        "short": "Permanently remove sensitive content.",
        "meta_title": "Redact PDF Online - Permanently Remove Text | PDFJantaParty",
        "meta_description": "Redact a PDF online: draw boxes over sensitive information and permanently remove it from the file, not just cover it. Free, no sign-up.",
        "tagline": "Black out sensitive details and remove the content underneath for good.",
        "howto": "How to redact a PDF",
        "steps": [
            ("Open your PDF", "Choose the PDF that contains sensitive details."),
            ("Mark the areas", "Drag boxes over anything that must be removed, on as many pages as you need."),
            ("Apply and download", "Apply the redactions and save the new PDF."),
        ],
        "benefits": [
            ("Truly removed", "The text and image content under each box is removed from the file, not just covered."),
            ("Any number of areas", "Mark several areas across several pages in one go."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Is redaction permanent?", "Yes. The content under each marked area is removed from the new PDF, so it can't be recovered by selecting or copying text. Your original file is not changed."),
            ("How is this different from a white box?", "A white box only covers content, which can still be selected or extracted from the file. Redaction removes the content itself."),
            ("Should I check the result?", "Always. Open the redacted PDF and try to select text in the blacked-out areas to confirm it is gone before you share it."),
        ],
        "related": ["protect", "edit", "sign", "unlock"],
    },
    {
        "key": "protect", "slug": "protect-pdf", "template": "protect_pdf.html", "category": "security",
        "icon": "🔒", "name": "Protect PDF", "processing": "server",
        "short": "Lock a PDF with a password.",
        "meta_title": "Protect PDF with a Password Online - Encrypt PDF | PDFJantaParty",
        "meta_description": "Add a password to a PDF online with AES-256 encryption so only people with the password can open it. Free, with no sign-up.",
        "tagline": "Lock a PDF with a password so only people who know it can open it.",
        "howto": "How to password-protect a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to protect."),
            ("Set a password", "Enter the password you want people to use."),
            ("Download the protected PDF", "The new file asks for the password when opened."),
        ],
        "benefits": [
            ("AES-256 encryption", "A strong, widely used standard for protecting documents."),
            ("Works anywhere", "Any PDF reader will ask for the password."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("What kind of encryption is used?", "AES-256."),
            ("Can you recover my password if I forget it?", "No. We don't keep your password, so a forgotten password means the file can't be opened. Store it somewhere safe."),
            ("Can I remove the password later?", "Yes, with Unlock PDF - you will need the password."),
        ],
        "related": ["unlock", "redact", "sign", "compress"],
    },
    {
        "key": "unlock", "slug": "unlock-pdf", "template": "unlock_pdf.html", "category": "security",
        "icon": "🔓", "name": "Unlock PDF", "processing": "server",
        "short": "Remove a password you know from a PDF.",
        "meta_title": "Unlock PDF - Remove PDF Password Online | PDFJantaParty",
        "meta_description": "Remove the password from a PDF you have the password for, so it opens without one. Free, with no sign-up.",
        "tagline": "Remove the password from a PDF so it opens without asking.",
        "howto": "How to remove a password from a PDF",
        "steps": [
            ("Upload your PDF", "Choose the protected PDF."),
            ("Enter its password", "Type the password you were given."),
            ("Download the unlocked PDF", "The new file opens without a password."),
        ],
        "benefits": [
            ("Opens without a prompt", "Skip typing the password every time."),
            ("Contents unchanged", "Only the password is removed."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("Can you unlock a PDF if I forgot the password?", "No. You need the correct password. This tool removes a password you know; it doesn't guess or crack passwords."),
            ("What happens if I enter the wrong password?", "The tool tells you the password is incorrect and no file is produced."),
            ("Can I add the password back later?", "Yes, with Protect PDF."),
        ],
        "related": ["protect", "redact", "compress", "merge"],
    },
    {
        "key": "rotate", "slug": "rotate-pdf", "template": "simple_tool.html", "category": "organize",
        "icon": "🔄", "name": "Rotate PDF", "processing": "server",
        "short": "Turn sideways or upside-down pages the right way up.",
        "meta_title": "Rotate PDF Pages Online Free | PDFJantaParty",
        "meta_description": "Rotate all or selected pages of a PDF by 90, 180 or 270 degrees online. Fix sideways scans and download the result. Free, with no sign-up.",
        "tagline": "Fix sideways or upside-down pages in a few seconds.",
        "howto": "How to rotate a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF with the pages that need turning."),
            ("Pick the angle and pages", "Choose 90, 180 or 270 degrees. Leave the pages box empty to turn every page, or type pages such as 2, 5-7."),
            ("Download the result", "Save the new PDF with the pages turned."),
        ],
        "benefits": [
            ("Turn only what you need", "Rotate the whole file or just the pages you list."),
            ("Good for scans", "Fix pages that came out sideways from a phone or scanner."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I rotate one page of a PDF?", "Upload the PDF, choose an angle, type the page number in the pages box, and download the new file."),
            ("Which way does 90 degrees turn the page?", "90 degrees turns the page clockwise. Use 270 degrees to turn it anticlockwise."),
            ("Will the quality change?", "No. The pages are only turned, so text and images stay as they were."),
        ],
        "related": ["rearrange", "merge", "remove", "compress"],
        "context": {"form": {
            "endpoint": "/rotate-pdf-action", "button": "Rotate & Download", "download": "Rotated.pdf",
            "heading": "Rotate PDF", "intro": "Upload a PDF, choose how to turn it, and download the result.",
            "fields": [
                {"name": "angle", "label": "Rotate by:", "type": "select", "default": "90",
                 "options": [["90", "90\u00b0 clockwise"], ["180", "180\u00b0 (upside down)"], ["270", "270\u00b0 (90\u00b0 anticlockwise)"]]},
                {"name": "pages", "label": "Pages (optional):", "type": "text", "placeholder": "Leave empty for all pages, or e.g. 2, 5-7"},
            ]}},
    },
    {
        "key": "pagenumbers", "slug": "add-page-numbers-to-pdf", "template": "simple_tool.html", "category": "edit",
        "icon": "🔢", "name": "Add Page Numbers", "processing": "server",
        "short": "Put page numbers on every page of a PDF.",
        "meta_title": "Add Page Numbers to PDF Online Free | PDFJantaParty",
        "meta_description": "Add page numbers to a PDF online. Choose the position, the starting number and the style, then download the numbered PDF. Free, with no sign-up.",
        "tagline": "Number every page of a PDF and choose where the number goes.",
        "howto": "How to add page numbers to a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to number."),
            ("Choose position and style", "Pick a corner or the centre, the first number, and plain numbers or Page 1 of N."),
            ("Download the numbered PDF", "Save the new file with page numbers on every page."),
        ],
        "benefits": [
            ("Six positions", "Top or bottom, left, centre or right."),
            ("Any starting number", "Start at 1, or at another number if the file continues a longer document."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I add page numbers to a PDF?", "Upload the PDF, choose where the numbers go and the style, and download the new file."),
            ("Can I start numbering from a number other than 1?", "Yes. Type the number you want the first page to have in the starting-number box."),
            ("Can I skip the first page?", "Not in this tool. Split the cover page off first, number the rest, then join them again with Merge PDF."),
        ],
        "related": ["merge", "rearrange", "watermark", "compress"],
        "context": {"form": {
            "endpoint": "/page-numbers-action", "button": "Add Numbers & Download", "download": "With_Page_Numbers.pdf",
            "heading": "Add Page Numbers", "intro": "Upload a PDF, choose where the numbers go, and download the result.",
            "fields": [
                {"name": "position", "label": "Position:", "type": "select", "default": "bottom-center",
                 "options": [["bottom-center", "Bottom centre"], ["bottom-right", "Bottom right"], ["bottom-left", "Bottom left"],
                             ["top-center", "Top centre"], ["top-right", "Top right"], ["top-left", "Top left"]]},
                {"name": "style", "label": "Style:", "type": "select", "default": "plain",
                 "options": [["plain", "1, 2, 3"], ["page_of", "Page 1 of 10"]]},
                {"name": "start", "label": "First page number:", "type": "number", "default": "1", "min": "0"},
            ]}},
    },
    {
        "key": "watermark", "slug": "add-watermark-to-pdf", "template": "simple_tool.html", "category": "edit",
        "icon": "💧", "name": "Add Watermark", "processing": "server",
        "short": "Stamp your own text, like DRAFT or CONFIDENTIAL, on every page.",
        "meta_title": "Add Text Watermark to PDF Online Free | PDFJantaParty",
        "meta_description": "Add a text watermark such as DRAFT or CONFIDENTIAL to every page of a PDF online. Choose diagonal or straight and the strength. Free, with no sign-up.",
        "tagline": "Add a text watermark to every page of your PDF.",
        "howto": "How to add a watermark to a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to mark."),
            ("Type the watermark", "Enter text such as DRAFT or CONFIDENTIAL, then choose diagonal or straight and how strong it looks."),
            ("Download the marked PDF", "Save the new file with the watermark on every page."),
        ],
        "benefits": [
            ("Your own text", "Use any short English text or numbers."),
            ("Diagonal or straight", "Choose the layout that suits the document."),
            ("Free, no sign-up", "No account, and we add no watermark of our own."),
        ],
        "faq": [
            ("How do I add a watermark to a PDF?", "Upload the PDF, type the watermark text, choose the layout, and download the new file."),
            ("Can I use Hindi text?", "Not yet. Watermarks support English letters, numbers and common symbols only."),
            ("Can the watermark be removed later?", "It is drawn on top of the pages, so keep your original file if you may need a version without it."),
        ],
        "related": ["pagenumbers", "protect", "redact", "merge"],
        "context": {"form": {
            "endpoint": "/watermark-pdf-action", "button": "Add Watermark & Download", "download": "Watermarked.pdf",
            "heading": "Add Watermark", "intro": "Upload a PDF, type the watermark text, and download the result.",
            "fields": [
                {"name": "text", "label": "Watermark text:", "type": "text", "required": True, "placeholder": "e.g. CONFIDENTIAL", "maxlength": "60"},
                {"name": "layout", "label": "Layout:", "type": "select", "default": "diagonal",
                 "options": [["diagonal", "Diagonal"], ["straight", "Straight across"]]},
                {"name": "opacity", "label": "Strength:", "type": "select", "default": "0.25",
                 "options": [["0.15", "Light"], ["0.25", "Medium"], ["0.45", "Strong"]]},
            ]}},
    },
    {
        "key": "crop", "slug": "crop-pdf", "template": "simple_tool.html", "category": "edit",
        "icon": "📐", "name": "Crop PDF", "processing": "server",
        "short": "Trim white margins or scanner edges off every page.",
        "meta_title": "Crop PDF Pages Online Free - Trim PDF Margins | PDFJantaParty",
        "meta_description": "Crop a PDF online by trimming margins from every page. Enter the amount to cut from each side in millimetres and download the result. Free, with no sign-up.",
        "tagline": "Trim margins or scanner edges off every page of a PDF.",
        "howto": "How to crop a PDF",
        "steps": [
            ("Upload your PDF", "Choose the PDF you want to trim."),
            ("Enter the margins", "Type how many millimetres to cut from the left, right, top and bottom."),
            ("Download the cropped PDF", "Save the new file with the edges removed."),
        ],
        "benefits": [
            ("Remove scanner borders", "Cut away dark edges or empty margins."),
            ("Each side separately", "Trim only the sides that need it."),
            ("Free, no sign-up", "No account and no watermark."),
        ],
        "faq": [
            ("How do I crop a PDF?", "Upload the PDF, enter how much to cut from each side in millimetres, and download the new file."),
            ("Does cropping apply to every page?", "Yes. The same margins are cut from every page in the file."),
            ("How many millimetres is a normal margin?", "A typical printed margin is 10 to 25 mm. Start small, such as 10, and check the result."),
        ],
        "related": ["rearrange", "rotate", "compress", "remove"],
        "context": {"form": {
            "endpoint": "/crop-pdf-action", "button": "Crop & Download", "download": "Cropped.pdf",
            "heading": "Crop PDF", "intro": "Upload a PDF, enter how much to trim from each side, and download the result.",
            "fields": [
                {"name": "left", "label": "Left (mm):", "type": "number", "default": "0", "min": "0"},
                {"name": "right", "label": "Right (mm):", "type": "number", "default": "0", "min": "0"},
                {"name": "top", "label": "Top (mm):", "type": "number", "default": "0", "min": "0"},
                {"name": "bottom", "label": "Bottom (mm):", "type": "number", "default": "0", "min": "0"},
            ]}},
    },
]

# ----------------------------------------------------------------------------
# "PDF Mantri ji" mascot copy: the slogan printed on the banner at the top of
# each tool page, and the line shown while a file is being processed.
# ----------------------------------------------------------------------------

MANTRI_COPY = {
    "resize-image": ("Photo Ka Naap-Tol, Bilkul Form Ke Hisaab Se!",
                     "Measuring your picture with a tailor's tape..."),
    "rotate": ("Seedha Karo Pages, Ulte Pulte Nahi Chalega!",
               "Setting your sideways pages upright..."),
    "pagenumbers": ("Har Page ka Number, Har Page ka Hisaab!",
                    "Giving every page its roll number..."),
    "watermark": ("Har Page Par Apni Mohar, Pakki Sarkari Chhap!",
                  "Stamping the official seal on every page..."),
    "crop": ("Faltu Kinare Kaato, Kaam ki Baat Rakho!",
             "Trimming the extra margins off your pages..."),
    # Organize
    "merge": ("Ek PDF, Shreshtha PDF \u2014 Saare Pages ka Sath Sabka Vikaas!",
              "Mantri ji is forming a grand coalition of your pages..."),
    "split": ("Alag-Alag Hisse, Apni-Apni Sarkaar \u2014 Divide PDF and Rule the PDF!",
              "Conducting peaceful partition of your PDF..."),
    "remove": ("Faltu Pages Hatao, PDF Bachao!",
               "Disqualifying unwanted pages from the house..."),
    "rearrange": ("Har Page Ko Milega Sahi Pad \u2014 Order Set Karein!",
                  "Reshuffling the PDF cabinet..."),
    # Optimize
    "compress": ("Abki Baar, 100KB Ke Paar!",
                 "Cutting heavy file weight while protecting your quality..."),
    "compress-image": ("Photo Ho Ya Signature, Sarkari Form Mein Fit Baithega!",
                       "Tailoring your photo & signature to exact KB limits..."),
    # Convert to PDF
    "jpg-to-pdf": ("Bikhri Hui Photos Ko Ek PDF Mein Bandhein!",
                   "Swearing in your JPG & PNG images as official PDF..."),
    "word-to-pdf": ("Docx Ka Yug Khatam, Ab Har Jagah PDF Raj!",
                    "Locking your Word layout into a clean, shareable PDF..."),
    "ppt-to-pdf": ("Har Slide Ko Banayein Pakka Dastavez!",
                   "Converting your speech slides into permanent record..."),
    "excel-to-pdf": ("Hisaab-Kitaab Pakka \u2014 Sheets Se Seedha PDF!",
                     "Auditing rows and columns into clean PDF pages..."),
    "html-to-pdf": ("Webpage Ko Pakad Kar PDF Mein Qaid Karein!",
                    "Printing the internet into your personal file..."),
    # Convert from PDF
    "pdf-to-jpg": ("Har Page Ki Ek Saaf Tasveer \u2014 HD Mein Nikalein!",
                   "Developing sharp snapshots of every page..."),
    "pdf-to-word": ("Locked PDF Ko Azaadi Dilayein \u2014 Dobara Edit Karein!",
                    "Liberating your text back into editable Word..."),
    "pdf-to-ppt": ("Report Se Seedha Rally Presentation Banayein!",
                   "Turning dry PDF pages into presentation slides..."),
    "pdf-to-excel": ("PDF Mein Phanse Tables Ko Azaad Karein!",
                     "Extracting every number cleanly into Excel cells..."),
    "pdf-to-pdfa": ("Sadiyon Tak Surakshit \u2014 Sarkari Archive Standard!",
                    "Preserving your document in long-term archive format..."),
    # Edit & sign
    "edit": ("Kalam Hamari, Faisla Aapka \u2014 Seedha PDF Badlein!",
             "Passing an official amendment to your PDF text..."),
    "ocr": ("Dhundhle Scan Ko Padhne Layak Banayein \u2014 Andha Kanoon Khatam!",
            "Giving your scanned image X-ray reading vision..."),
    "sign": ("Ghar Baithe Hastakshar \u2014 Mantri Ji Ki Mohar Lagayein!",
             "Stamping your official signature and seal..."),
    # Security
    "redact": ("Gupt Jaankari Pe Kaali Syahi \u2014 Koi Leak Nahi Hoga!",
               "Blacking out classified secrets permanently..."),
    "protect": ("Z-Plus Security \u2014 Bina Password Koi Khol Nahi Sakta!",
                "Deploying Z-Plus password guards around your file..."),
    "unlock": ("Apni Hi File Ka Taala Kholein \u2014 Azadi Payein!",
               "Opening the lock with your authorized key..."),
}

for _t in TOOLS:
    _slogan, _loading = MANTRI_COPY[_t["key"]]   # KeyError here = a tool is missing copy
    _t["slogan"] = _slogan
    # Every loading line starts with "Mantri ji is ..." (added here so each line below can just start with the action).
    if not _loading.startswith("Mantri ji is"):
        _loading = "Mantri ji is " + _loading[0].lower() + _loading[1:]
    _t["loading"] = _loading


# ----------------------------------------------------------------------------
# Helpers used by the Flask app and templates
# ----------------------------------------------------------------------------

_BY_KEY = {t["key"]: t for t in TOOLS}
_BY_SLUG = {t["slug"]: t for t in TOOLS}


def get_tool(key):
    return _BY_KEY[key]


def tool_url(tool):
    return "/" + tool["slug"]


def canonical(path):
    return SITE_URL + (path if path.startswith("/") else "/" + path)


def faq_for(tool):
    """Tool-specific FAQ + the per-tool privacy answer + a short pricing answer."""
    items = list(tool["faq"])
    if tool.get("faq_only"):          # translated pages carry their own complete FAQ
        return items
    items.append(PRIVACY_FAQ[tool["processing"]])
    items.append((f"Is {tool['name']} free?", f"Yes. {tool['name']} is free to use and doesn't need an account."))
    return items


def related_tools(tool):
    return [
        {"name": r["name"], "icon": r["icon"], "short": r["short"], "url": tool_url(r)}
        for r in (_BY_KEY[k] for k in tool["related"])
    ]


# Related links under each tool, worded the way people search. Only existing pages.
_PDF_LINKS = [
    ("PDF compress to 100 KB", "/compress-pdf-to-100kb"),
    ("PDF compress to 50 KB", "/compress-pdf-to-50kb"),
    ("PDF compress to 20 KB", "/compress-pdf-to-20kb"),
    ("PDF size reducer: 200 KB, 500 KB or any size", "/compress-pdf"),
    ("Merge marksheets into one PDF", "/merge-pdf"),
    ("PDF to JPG converter", "/pdf-to-jpg"),
]
_PHOTO_LINKS = [
    ("Reduce photo size to 20 KB", "/compress-image-to-20kb"),
    ("Reduce signature size to 10 KB", "/compress-image-to-10kb"),
    ("Photo size in KB: 50 KB", "/compress-image-to-50kb"),
    ("Photo size in KB: 100 KB", "/compress-image-to-100kb"),
    ("Reduce photo to 15, 30 or 40 KB", "/compress-image"),
    ("Photo resizer in pixels (3.5 x 4.5 cm)", "/resize-image"),
]
_HINGLISH_LINKS = [
    ("PDF size kam kare to 100KB", "/hinglish/compress-pdf-to-100kb"),
    ("PDF ka size 50KB kaise kare", "/hinglish/compress-pdf-to-50kb"),
    ("PDF ka size 20KB kaise kare", "/hinglish/compress-pdf-to-20kb"),
    ("PDF ka size kam kaise kare", "/hinglish/compress-pdf"),
    ("Photo size kam kaise kare", "/hinglish/compress-image"),
    ("Marksheet PDF ko ek file mein jodein", "/hinglish/merge-pdf"),
]
SEARCH_LINKS = {}
for _s in ["compress-pdf", "compress-pdf-to-100kb", "compress-pdf-to-50kb", "compress-pdf-to-20kb",
           "merge-pdf", "pdf-to-jpg", "jpg-to-pdf"]:
    SEARCH_LINKS[_s] = _PDF_LINKS
for _s in ["compress-image", "compress-image-to-10kb", "compress-image-to-20kb",
           "compress-image-to-50kb", "compress-image-to-100kb", "resize-image"]:
    SEARCH_LINKS[_s] = _PHOTO_LINKS
for _s in ["compress-pdf", "compress-pdf-to-100kb", "compress-pdf-to-50kb", "compress-pdf-to-20kb",
           "merge-pdf", "compress-image"]:
    SEARCH_LINKS["hinglish/" + _s] = _HINGLISH_LINKS


def prepare_tool(tool):
    """Everything the templates need for one tool, in a plain dict."""
    data = dict(tool)
    data["url"] = tool_url(tool)
    data["faq_all"] = faq_for(tool)
    data["related_tools"] = related_tools(tool)
    data["search_links"] = [(text, url) for text, url in SEARCH_LINKS.get(tool["slug"], [])
                            if url != data["url"]]
    data["h1"] = tool.get("h1", tool["name"])
    data.setdefault("base_slug", tool["slug"])
    return data


def _ld(obj):
    # "</" would end the <script> block early, so it is escaped.
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def breadcrumb_ld(trail):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": canonical(path)}
            for i, (name, path) in enumerate(trail)
        ],
    }


def seo_for_tool(tool):
    url = canonical(tool_url(tool))
    schema = [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": tool["name"],
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Web",
            "url": url,
            "description": tool["meta_description"],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq_for(tool)
            ],
        },
        breadcrumb_ld([("Home", "/"), ("All PDF Tools", "/tools"), (tool["name"], tool_url(tool))]),
    ]
    return {
        "title": tool["meta_title"],
        "description": tool["meta_description"],
        "canonical": url,
        "noindex": False,
        "schema": [_ld(s) for s in schema],
        "alternates": compress_alternates(tool),
    }


def seo_for_home():
    schema = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "alternateName": ["PDF Janta Party", "PDF Janata Party", "PDFJanataParty", "PDFJantaParty"],
        "url": canonical("/"),
    }
    return {
        "title": "PDFJantaParty (PDF Janta Party): Free Online PDF Tools",
        "description": "Free online PDF tools: merge, split, compress to 20 KB, 50 KB or 100 KB, convert to and from Word, Excel and JPG, edit, sign and protect PDFs. No sign-up.",
        "canonical": canonical("/"),
        "noindex": False,
        "schema": [_ld(schema)],
    }


def seo_for_hub():
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "PDF tools",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t["name"], "url": canonical(tool_url(t))}
            for i, t in enumerate(TOOLS)
        ],
    }
    return {
        "title": "All Free PDF Tools - Merge, Compress, Edit | PDFJantaParty",
        "description": "Browse every free PDF tool: merge, split, compress, convert to and from Word, Excel and JPG, edit, OCR, sign, redact, protect and unlock. No sign-up.",
        "canonical": canonical("/tools"),
        "noindex": False,
        "schema": [_ld(items), _ld(breadcrumb_ld([("Home", "/"), ("All PDF Tools", "/tools")]))],
    }


def tools_by_category():
    return [
        {
            "key": key, "name": name, "blurb": blurb,
            "tools": [dict(t, url=tool_url(t)) for t in TOOLS if t["category"] == key],
        }
        for key, name, blurb in CATEGORIES
    ]


LEGAL_PAGES = {
    "privacy": ("Privacy Policy", "How PDFJantaParty handles the files you upload and the little data it collects."),
    "terms": ("Terms of Use", "The simple rules for using PDFJantaParty's free PDF tools."),
    "free-limits": ("Free Use and Limits", "What is free on PDFJantaParty, what limits to expect, and whether there is any paid plan."),
    "pdfjantaparty-vs-ilovepdf": ("PDFJantaParty vs iLovePDF", "An honest, short comparison of PDFJantaParty and iLovePDF: tools, limits, privacy and who each one suits."),
    "about": ("About PDFJantaParty", "Who runs PDFJantaParty, why it exists, and how it is unrelated to any political party."),
}


def seo_for_legal(key):
    title, desc = LEGAL_PAGES[key]
    return {
        "title": f"{title} | PDFJantaParty",
        "description": desc,
        "canonical": canonical("/" + key),
        "noindex": False,
        "schema": [_ld(breadcrumb_ld([("Home", "/"), (title, "/" + key)]))],
    }

# ---------------------------------------------------------------------------
# "Compress PDF to 100 KB / 50 KB / 20 KB": one page per popular size. They use
# the same compress tool, with the size already chosen and text written for that size.
# ---------------------------------------------------------------------------

SIZE_PAGES = {
    100: {
        "slug": "compress-pdf-to-100kb",
        "label": "100 KB",
        "tagline": "Get a PDF under 100 KB for application forms and upload portals.",
        "meta_description": "Compress a PDF to under 100 KB online. Upload it, 100 KB is already selected, and download the smaller file. Free, with no sign-up.",
        "intro": "Many online forms, job portals and document-upload sections accept files only up to around 100 KB. A normal scan is usually far bigger than that. This page has 100 KB already chosen, so you only need to upload your PDF and press the button. Always check the exact limit on your own form, because every portal sets its own.",
        "tips_title": "Tips for getting a PDF under 100 KB",
        "tips": [
            ("Scan at a lower setting", "If you are scanning, 150 DPI in black and white or grayscale is usually enough to read, and much smaller than a 300 or 600 DPI colour scan."),
            ("Keep only the pages you need", "Fewer pages means a smaller file. Delete extra pages first with the Remove PDF Pages tool."),
            ("Check the result before you upload", "Open the compressed file and zoom in to make sure the text is still easy to read."),
        ],
        "faq": [
            ("How do I compress a PDF to under 100 KB?", "Upload your PDF on this page, leave 100 KB selected, click Compress PDF, and download the result."),
            ("Will my PDF still be readable at 100 KB?", "Usually yes for text documents and simple scans. If the file is full of large photos it may look softer, so check it before you upload it anywhere."),
            ("What if it is still bigger than 100 KB?", "The result page tells you if the target could not be reached. Try fewer pages, a lower-resolution scan, or a slightly larger size such as 200 KB if your form allows it."),
        ],
    },
    50: {
        "slug": "compress-pdf-to-50kb",
        "label": "50 KB",
        "tagline": "Squeeze a PDF under 50 KB for strict upload limits.",
        "meta_description": "Compress a PDF to under 50 KB online. Upload it, 50 KB is already selected, and download the smaller file. Free, with no sign-up.",
        "intro": "A 50 KB limit is tight. It is realistic for one or two pages, such as a single certificate, ID page or application page, but hard for long scans. This page has 50 KB already chosen. Check the exact limit on your form first, because some portals allow more.",
        "tips_title": "Tips for getting a PDF under 50 KB",
        "tips": [
            ("Compress one document at a time", "A single page is far easier to bring under 50 KB than a long file. Split a big PDF first with the Split PDF tool."),
            ("Use black and white scans", "Colour and photos take most of the space. A plain black-and-white scan compresses much further."),
            ("Expect some loss of sharpness", "At this size the tool may turn pages into compressed images, so text can look softer and may no longer be selectable. Check it before you submit."),
        ],
        "faq": [
            ("How do I compress a PDF to 50 KB?", "Upload your PDF on this page, leave 50 KB selected, click Compress PDF, and download the result."),
            ("Can a long PDF fit in 50 KB?", "Rarely. Long or image-heavy PDFs usually cannot go that small without becoming hard to read. Split it into smaller files, or use a higher limit if your form allows."),
            ("Why did my text become unselectable?", "To reach a very small size the tool can convert pages into compressed images. The page looks the same, but the text is part of the picture."),
        ],
    },
    20: {
        "slug": "compress-pdf-to-20kb",
        "label": "20 KB",
        "tagline": "Shrink a PDF to 20 KB for the smallest upload limits.",
        "meta_description": "Compress a PDF to under 20 KB online. Upload it, 20 KB (Exam Mode) is already selected, and download the smaller file. Free, with no sign-up.",
        "intro": "20 KB is very small, about the size of a short email. It works best for a single page that is mostly text or a simple scan. This page uses our 20 KB Exam Mode preset, so it is already selected. If your form says 20 KB, check whether the limit is for a PDF or for an image, because a photo or signature is better handled by the Compress Image tool.",
        "tips_title": "Tips for getting a PDF under 20 KB",
        "tips": [
            ("Start with one page", "Only one page, ideally mostly text, has a good chance of fitting. Split a longer PDF first."),
            ("Use a photo or signature tool for images", "For a photo or signature that must be 20 KB, use the Compress Image tool instead."),
            ("Check the result carefully", "At this size the quality drops a lot. Zoom in to confirm names, numbers and dates are still readable."),
        ],
        "faq": [
            ("How do I compress a PDF to 20 KB?", "Upload your PDF on this page, leave 20 KB (Exam Mode) selected, click Compress PDF, and download the result."),
            ("Is 20 KB enough for a PDF?", "Only for a short document, usually one page. Many PDFs cannot reach 20 KB without becoming hard to read, and the result page will tell you when the target was not reached."),
            ("What is the smallest size I can choose?", "10 KB, using the custom option on the main Compress PDF page."),
        ],
    },
}


IMAGE_SIZE_PAGES = {
    10: {
        "slug": "compress-image-to-10kb",
        "label": "10 KB",
        "tagline": "Get a signature or small image down to 10 KB.",
        "meta_description": "Compress an image to under 10 KB online. Upload your JPG, PNG or WebP, 10 KB is already selected, and download the smaller picture. Free, no sign-up.",
        "intro": "10 KB is very small, so it is mostly asked for a signature or a tiny image. This page has 10 KB already chosen, so you only need to upload your picture and press the button. The tool lowers the quality first and, if that is not enough, makes the picture smaller in pixels. Always check the exact size and format your form asks for, because every portal sets its own.",
        "tips_title": "Tips for getting an image under 10 KB",
        "tips": [
            ("Crop tightly", "Cut away empty space around a signature before you upload it. Less picture means a smaller file."),
            ("Use dark ink on plain white paper", "A clean black-on-white signature compresses far better than one on a patterned or shadowed background."),
            ("Check the result", "Open the downloaded picture and zoom in to make sure it is still clear, and look at its size in your file properties."),
        ],
        "faq": [
            ("How do I reduce an image to 10 KB?", "Upload your image on this page, leave 10 KB selected, click Compress Image, and download the result."),
            ("Will the picture look different at 10 KB?", "Yes, it will be smaller and softer than the original. Simple pictures such as a signature on white paper cope well. Detailed photos lose more."),
            ("What if my form asks for a different size or format?", "The result is always a JPG. Pick another size from the list or type your own. If your form needs a PNG or a specific width and height, this tool does not set those."),
        ],
    },
    20: {
        "slug": "compress-image-to-20kb",
        "label": "20 KB",
        "tagline": "Reduce a photo or signature to 20 KB for application forms.",
        "meta_description": "Compress an image to under 20 KB online. Upload your JPG, PNG or WebP, 20 KB (Exam) is already selected, and download the smaller picture. Free, no sign-up.",
        "intro": "A 20 KB limit is common for signatures and small photos on application forms. This page has our 20 KB Exam preset already chosen, so you only need to upload your picture and press the button. Check the exact limit on your own form first, because some portals allow more and some ask for a minimum size too.",
        "tips_title": "Tips for getting an image under 20 KB",
        "tips": [
            ("Start from a smaller picture", "A phone photo can be several megabytes. If you can, take or crop a smaller one first. The tool will shrink it anyway, but you keep more detail."),
            ("Keep the background plain", "Plain backgrounds compress much better than busy ones, so photograph yourself or your signature against a plain wall or white paper."),
            ("Check the result before you upload", "Zoom in on the downloaded picture. If it looks too soft, try 50 KB if your form allows it."),
        ],
        "faq": [
            ("How do I compress an image to 20 KB?", "Upload your image on this page, leave 20 KB (Exam) selected, click Compress Image, and download the result."),
            ("Can a large photo be reduced to 20 KB?", "Usually yes, but it will be much smaller and softer than the original. The tool lowers quality first and then shrinks the picture's dimensions if needed."),
            ("What format is the result?", "A JPG. PNG and WebP pictures are converted to JPG, so transparent areas become solid."),
        ],
    },
    50: {
        "slug": "compress-image-to-50kb",
        "label": "50 KB",
        "tagline": "Reduce a photo to 50 KB for forms and portals.",
        "meta_description": "Compress an image to under 50 KB online. Upload your JPG, PNG or WebP, 50 KB is already selected, and download the smaller picture. Free, no sign-up.",
        "intro": "50 KB is a common limit for passport-style photos on application forms and portals. This page has 50 KB already chosen, so you only need to upload your picture and press the button. Check the exact limit and any size in pixels on your own form, because every portal sets its own.",
        "tips_title": "Tips for getting a photo under 50 KB",
        "tips": [
            ("Use good light", "A sharp, evenly lit photo looks better after compression than a dark or blurry one."),
            ("Frame the photo before you compress", "Crop it the way the form wants first, so you do not lose quality twice."),
            ("Check the result", "Open the downloaded picture and look at your face or text closely. If it is too soft, try 100 KB if your form allows it."),
        ],
        "faq": [
            ("How do I reduce an image to 50 KB?", "Upload your image on this page, leave 50 KB selected, click Compress Image, and download the result."),
            ("Will the quality drop a lot at 50 KB?", "Usually a little. A normal photo stays clear enough for a form. Very large or very detailed pictures lose more."),
            ("Does this change the picture's width and height?", "Only if it has to. The tool lowers quality first, and shrinks the dimensions step by step only when that is not enough to reach the target."),
        ],
    },
    100: {
        "slug": "compress-image-to-100kb",
        "label": "100 KB",
        "tagline": "Reduce a photo or scan to 100 KB for upload portals.",
        "meta_description": "Compress an image to under 100 KB online. Upload your JPG, PNG or WebP, 100 KB is already selected, and download the smaller picture. Free, no sign-up.",
        "intro": "100 KB is a common limit for photos and scanned pictures of documents on upload portals. This page has 100 KB already chosen, so you only need to upload your picture and press the button. Check the exact limit on your own form, and if it asks for a PDF instead of an image, use the Compress PDF tool or turn your picture into a PDF first.",
        "tips_title": "Tips for getting an image under 100 KB",
        "tips": [
            ("Scan flat and straight", "A straight, well-lit scan compresses better and stays easier to read."),
            ("Check that text is readable", "For a picture of a document, zoom in after compressing to make sure names, numbers and dates are still clear."),
            ("Need a PDF instead?", "Use JPG to PDF to turn the picture into a PDF, then Compress PDF if the PDF is still too big."),
        ],
        "faq": [
            ("How do I compress an image to 100 KB?", "Upload your image on this page, leave 100 KB selected, click Compress Image, and download the result."),
            ("Will a scanned document still be readable?", "Usually yes at 100 KB for a single page. Check the result and zoom in before you upload it."),
            ("What format is the result?", "A JPG. PNG and WebP pictures are converted to JPG, so transparent areas become solid."),
        ],
    },
}


def image_size_page_tool(kb):
    """The Compress Image tool, re-labelled for one popular size."""
    page = IMAGE_SIZE_PAGES[kb]
    label = page["label"]
    tool = dict(_BY_KEY["compress-image"])
    tool.update({
        # a separate key keeps these English-only pages out of the Hindi/Hinglish switcher
        "key": "compress-image-size",
        "size_kb": kb,
        "slug": page["slug"],
        "name": f"Compress Image to {label}",
        "h1": f"Compress Image to {label}",
        "short": f"Reduce a photo or signature to {label}.",
        "meta_title": f"Compress Image to {label} Online Free | PDFJantaParty",
        "meta_description": page["meta_description"],
        "tagline": page["tagline"],
        "howto": f"How to compress an image to {label}",
        "steps": [
            ("Upload your image", "Choose a JPG, JPEG, PNG or WebP picture."),
            ("Check the size", f"{label} is already selected. You can still change it."),
            ("Compress and download", "Click Compress Image, then download the smaller picture."),
        ],
        "faq": page["faq"],
        "related": ["compress-image", "compress", "jpg-to-pdf", "pdf-to-jpg"],
    })
    return tool


def size_page_tool(kb):
    """The compress tool, re-labelled for one popular size."""
    page = SIZE_PAGES[kb]
    label = page["label"]
    tool = dict(_BY_KEY["compress"])
    tool.update({
        "size_kb": kb,
        "slug": page["slug"],
        "name": f"Compress PDF to {label}",
        "h1": f"Compress PDF to {label}",
        "short": f"Reduce a PDF to {label}.",
        "meta_title": f"Compress PDF to {label} Online Free | PDFJantaParty",
        "meta_description": page["meta_description"],
        "tagline": page["tagline"],
        "howto": f"How to compress a PDF to {label}",
        "steps": [
            ("Upload your PDF", "Choose the PDF that is too large."),
            ("Check the size", f"{label} is already selected. You can still change it."),
            ("Compress and download", "Click Compress PDF, then download the smaller file."),
        ],
        "faq": page["faq"],
        "related": ["compress", "compress-image", "split", "remove"],
    })
    return tool


# ---------------------------------------------------------------------------
# Hindi / Hinglish versions of the Compress PDF pages (text lives in i18n_data.py)
# ---------------------------------------------------------------------------
import i18n_data
import i18n_tools


def _compress_which(tool):
    """"main", 20, 50 or 100 for the compress pages, otherwise None."""
    if tool.get("key") != "compress":
        return None
    return tool.get("size_kb") or "main"


def compress_alternates(tool):
    """hreflang links tying the English, Hindi and Hinglish versions of one page together."""
    which = _compress_which(tool)
    if which is None:
        if tool.get("key") in i18n_tools.TOOLS_I18N["hi"] and not tool.get("locale"):
            slug = tool["slug"]
            en = canonical("/" + slug)
            return [("en", en), ("hi", canonical("/hi/" + slug)),
                    ("hi-Latn", canonical("/hinglish/" + slug)), ("x-default", en)]
        return []
    slug = i18n_data.SIZE_SLUGS[which]
    en = canonical("/" + slug)
    return [
        ("en", en),
        ("hi", canonical("/hi/" + slug)),
        ("hi-Latn", canonical("/hinglish/" + slug)),
        ("x-default", en),
    ]


def localized_compress_tool(locale_key, which):
    """The compress tool (or one of its size pages) with Hindi or Hinglish text."""
    loc = i18n_data.LOCALES[locale_key]
    page = loc["pages"][which]
    base = size_page_tool(which) if which != "main" else _BY_KEY["compress"]
    tool = dict(base)
    tool.update({
        "slug": loc["prefix"] + "/" + i18n_data.SIZE_SLUGS[which],
        "name": page["name"],
        "h1": page["h1"],
        "meta_title": page["title"],
        "meta_description": page["description"],
        "tagline": page["tagline"],
        "howto": page["howto"],
        "steps": page["steps"],
        "benefits": page["benefits"],
        "faq": [tuple(x) for x in page["faq"]],
        "faq_only": True,
        "locale": locale_key,
    })
    tool.pop("size_kb", None)
    tool["size_kb_real"] = which if which != "main" else None
    return tool


def seo_for_localized_compress(tool, locale_key, which):
    seo = seo_for_tool(tool)
    slug = i18n_data.SIZE_SLUGS[which]
    en = canonical("/" + slug)
    seo["alternates"] = [
        ("en", en),
        ("hi", canonical("/hi/" + slug)),
        ("hi-Latn", canonical("/hinglish/" + slug)),
        ("x-default", en),
    ]
    return seo


def localized_tool(locale_key, key):
    """One of the stage-2 tools (merge, split, ...) with Hindi or Hinglish text."""
    loc = i18n_data.LOCALES[locale_key]
    page = i18n_tools.TOOLS_I18N[locale_key][key]
    base = _BY_KEY[key]
    tool = dict(base)
    tool.update({
        "base_slug": base["slug"],
        "slug": loc["prefix"] + "/" + base["slug"],
        "name": page["name"],
        "h1": page["h1"],
        "meta_title": page["title"],
        "meta_description": page["description"],
        "tagline": page["tagline"],
        "howto": page["howto"],
        "steps": page["steps"],
        "benefits": page["benefits"],
        "faq": [tuple(x) for x in page["faq"]],
        "faq_only": True,
        "locale": locale_key,
        "t": page["t"],
    })
    return tool


def seo_for_localized_tool(tool):
    seo = seo_for_tool(tool)
    base = tool["base_slug"]
    en = canonical("/" + base)
    seo["alternates"] = [("en", en), ("hi", canonical("/hi/" + base)),
                         ("hi-Latn", canonical("/hinglish/" + base)), ("x-default", en)]
    return seo
