"""
Make a typed PDF much smaller while keeping its text as real, sharp text.

PDFs saved from a browser carry their own bulky fonts, often far bigger than
the words themselves. This rebuilds each page with the standard fonts that
every PDF reader already has, so no font has to be stored in the file.

It is deliberately cautious: it returns False (and the normal compressor takes
over) for anything it cannot copy faithfully, such as pictures, scans, Hindi
and other non-Latin text, rotated text, gradients or forms. It also reads the
new file back and compares the text with the original.
"""

import logging
import os
import unicodedata
import zlib

import pdfplumber
import pikepdf
from reportlab.pdfbase.pdfmetrics import stringWidth

logging.getLogger("pdfminer").setLevel(logging.ERROR)   # keeps the server log readable

MAX_PAGES = 60
MAX_SHAPES_PER_PAGE = 1500

_FAMILIES = {
    "sans": ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"),
    "serif": ("Times-Roman", "Times-Bold", "Times-Italic", "Times-BoldItalic"),
    "mono": ("Courier", "Courier-Bold", "Courier-Oblique", "Courier-BoldOblique"),
}
_SERIF = ("times", "georgia", "serif", "garamond", "cambria", "book", "roman", "minion")
_MONO = ("courier", "mono", "consol", "menlo")


class _Unsupported(Exception):
    pass


def _standard_font(name):
    low = (name or "").split("+")[-1].lower()
    if any(k in low for k in _MONO):
        family = "mono"
    elif any(k in low for k in _SERIF) and "sansserif" not in low.replace("-", ""):
        family = "serif"
    else:
        family = "sans"
    bold = any(k in low for k in ("bold", "black", "heavy"))
    italic = "italic" in low or "oblique" in low
    return _FAMILIES[family][(1 if bold else 0) + (2 if italic else 0)]


def _rgb(colour):
    if colour is None:
        return (0, 0, 0)
    if not isinstance(colour, (list, tuple)):
        colour = (colour,)
    if not all(isinstance(v, (int, float)) for v in colour):
        raise _Unsupported("pattern colour")
    if len(colour) == 1:
        return (colour[0],) * 3
    if len(colour) == 3:
        return tuple(colour)
    if len(colour) == 4:
        c, m, y, k = colour
        return ((1 - c) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))
    raise _Unsupported("colour space")


def _check_structure(path):
    """Refuse files with anything a text-and-boxes copy would lose."""
    with pikepdf.open(path) as pdf:
        if "/AcroForm" in pdf.Root or len(pdf.pages) > MAX_PAGES:
            raise _Unsupported("form or too long")
        for page in pdf.pages:
            if int(page.obj.get("/Rotate", 0)) % 360:
                raise _Unsupported("rotated page")
            res = page.obj.get("/Resources", {})
            for key in ("/XObject", "/Shading", "/Pattern"):
                if key in res and len(res[key].keys()):
                    raise _Unsupported("pictures or gradients")
            for state in res.get("/ExtGState", {}).values():
                if float(state.get("/ca", 1)) < 0.99 or "/SMask" in state and str(state["/SMask"]) != "/None":
                    raise _Unsupported("transparency")
            for annot in page.obj.get("/Annots", []):
                if str(annot.get("/Subtype")) != "/Link":
                    raise _Unsupported("comments or fields")


def _runs(chars):
    """Joins neighbouring letters that share a line and style."""
    run = None
    for ch in chars:
        if not ch.get("upright", True):
            raise _Unsupported("rotated text")
        text = unicodedata.normalize("NFKC", ch["text"])
        try:
            text.encode("cp1252")
        except UnicodeEncodeError:
            raise _Unsupported("letters outside the standard fonts")
        font = _standard_font(ch["fontname"])
        size = round(ch["size"], 1)
        base = ch["matrix"][5]
        colour = _rgb(ch.get("non_stroking_color"))
        same = (run and run["font"] == font and run["size"] == size and run["colour"] == colour
                and abs(run["y"] - base) < 0.4 and -0.2 * size < ch["x0"] - run["x1"] < 0.15 * size)
        if same:
            run["text"] += text
            run["x1"] = ch["x1"]
        else:
            if run:
                yield run
            run = {"text": text, "font": font, "size": size, "colour": colour,
                   "x0": ch["x0"], "x1": ch["x1"], "y": base}
    if run:
        yield run


def _letters(pdf):
    return "".join(
        "".join(unicodedata.normalize("NFKC", c["text"]) for c in page.chars).replace(" ", "").replace("\xa0", "")
        for page in pdf.pages)


def _n(value, places=1):
    """Shortest way to write a number."""
    text = f"{value:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        return "0"
    if text.startswith("0."):
        return text[1:]
    if text.startswith("-0."):
        return "-" + text[2:]
    return text


def _colour(rgb, stroke=False):
    if rgb[0] == rgb[1] == rgb[2]:
        return _n(rgb[0], 2) + (" G" if stroke else " g")
    return " ".join(_n(v, 2) for v in rgb) + (" RG" if stroke else " rg")


def _literal(text):
    data = text.encode("cp1252")
    return b"(" + data.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)").replace(b"\r", b"\\r") + b")"


def _merge(boxes):
    """Joins touching boxes of one colour (table cells) into single boxes."""
    for along in (0, 1):                     # first across a row, then down
        other = 1 - along
        boxes.sort(key=lambda b: (round(b[other], 1), round(b[other + 2], 1), b[along]))
        joined = []
        for box in boxes:
            last = joined[-1] if joined else None
            if (last and abs(last[other] - box[other]) < 0.2 and abs(last[other + 2] - box[other + 2]) < 0.2
                    and box[along] - (last[along] + last[along + 2]) < 0.6):
                end = max(last[along] + last[along + 2], box[along] + box[along + 2])
                last[along + 2] = end - last[along]
            else:
                joined.append(list(box))
        boxes = joined
    return boxes


def _draw_shapes(page, width, height, out, places, pale):
    """Boxes and lines, in painting order. Neighbours of one colour share one
    paint command, which saves a lot of bytes in tables."""
    pending, boxes, paint = [], [], None
    fill_now = None

    def flush():
        nonlocal pending, boxes
        if boxes:
            pending += [" ".join(_n(v, places) for v in box) + " re" for box in _merge(boxes)]
            boxes = []
        if pending:
            out.append((" ".join(pending) + " " + paint).encode())
            pending = []

    for shape in page.rects + page.lines + page.curves:
        fill = bool(shape.get("fill")) and shape["object_type"] != "line"
        stroke = bool(shape.get("stroke"))
        if not (fill or stroke):
            continue
        if fill and not stroke and _rgb(shape.get("non_stroking_color")) == (1, 1, 1) \
                and shape["width"] >= width * 0.98 and shape["height"] >= height * 0.98:
            continue                                  # plain white page background
        if pale < 1 and fill and not stroke and min(_rgb(shape.get("non_stroking_color"))) > pale:
            continue                                  # pale shading and gridlines
        operator = "B" if fill and stroke else "f" if fill else "S"
        fill_colour = _colour(_rgb(shape.get("non_stroking_color"))) if fill else fill_now
        if operator != paint or fill_colour != fill_now or stroke:
            flush()
            if fill and fill_colour != fill_now:
                out.append(fill_colour.encode())
                fill_now = fill_colour
            if stroke:
                out.append(f"{_colour(_rgb(shape.get('stroking_color')), True)} "
                           f"{_n(shape.get('linewidth') or 0.5, 2)} w".encode())
            paint = operator
        if shape["object_type"] == "rect":
            boxes.append((shape["x0"], shape["y0"], shape["width"], shape["height"]))
        else:
            points = [f"{_n(x, places)} {_n(height - top, places)}" for x, top in shape["pts"]]
            pending.append(points[0] + " m " + " ".join(pt + " l" for pt in points[1:]))
    flush()


def _draw_text(page, fonts, out, places):
    out.append(b"BT")
    style = colour = None
    stretch_now = 100
    line_x = line_y = 0.0
    for run in _runs(page.chars):
        if not run["text"].strip():
            continue
        name = fonts.setdefault(run["font"], "abcdefghijkl"[len(fonts)])
        if style != (name, run["size"]):
            style = (name, run["size"])
            out.append(f"/{name} {_n(run['size'])} Tf".encode())
        wanted = _colour(run["colour"])
        if colour != wanted:
            colour = wanted
            out.append(wanted.encode())
        natural = stringWidth(run["text"], run["font"], run["size"])
        stretch = 100.0 * (run["x1"] - run["x0"]) / natural if natural else 100.0
        stretch = int(round(min(130.0, max(75.0, stretch))))
        if abs(stretch - 100) <= 1:
            stretch = 100
        if stretch != stretch_now:
            stretch_now = stretch
            out.append(f"{stretch} Tz".encode())
        x, y = round(run["x0"], places), round(run["y"], places)
        out.append(f"{_n(x - line_x, places)} {_n(y - line_y, places)} Td".encode())
        line_x, line_y = x, y
        out.append(_literal(run["text"]) + b"Tj")
    out.append(b"ET")


# (decimal places for positions, lightest shading still drawn; 1 = draw all).
# Each step is a little smaller; the words are identical in all of them. The
# last one leaves out pale table gridlines and row shading.
_LEVELS = ((1, 1), (0, 1), (0, 0.95), (0, 0.85))


def rebuild(input_pdf, output_pdf, target_bytes=0):
    """Writes a smaller copy to output_pdf. Returns True only if it is faithful."""
    try:
        _check_structure(input_pdf)
        with pdfplumber.open(input_pdf) as source:       # read once, write as often as needed
            if not sum(len(p.chars) for p in source.pages):
                raise _Unsupported("no text")
            for places, pale in _LEVELS:
                _write(source, output_pdf, places, pale)
                if not target_bytes or os.path.getsize(output_pdf) <= target_bytes:
                    break
            wanted = _letters(source)

        with pdfplumber.open(output_pdf) as result:
            if _letters(result) != wanted:
                raise _Unsupported("text did not match")
        return True
    except _Unsupported as reason:
        logging.getLogger(__name__).info("Text rebuild skipped: %s", reason)
    except Exception:
        logging.getLogger(__name__).exception("Text rebuild failed")
    if os.path.exists(output_pdf):
        os.remove(output_pdf)
    return False


def _write(source, output_pdf, places, pale):
    new = pikepdf.new()
    fonts, font_objects = {}, {}
    for page in source.pages:
        width, height = float(page.width), float(page.height)
        if len(page.rects) + len(page.lines) + len(page.curves) > MAX_SHAPES_PER_PAGE:
            raise _Unsupported("too many drawings")
        out = []
        _draw_shapes(page, width, height, out, places, pale)
        _draw_text(page, fonts, out, places)
        resources = pikepdf.Dictionary()
        for base, name in fonts.items():
            if base not in font_objects:
                font_objects[base] = new.make_indirect(pikepdf.Dictionary(
                    Type=pikepdf.Name.Font, Subtype=pikepdf.Name.Type1,
                    BaseFont=pikepdf.Name("/" + base), Encoding=pikepdf.Name.WinAnsiEncoding))
            resources["/" + name] = font_objects[base]
        stream = pikepdf.Stream(new, b"")
        stream.write(zlib.compress(b" ".join(out), 9), filter=pikepdf.Name.FlateDecode)
        new_page = pikepdf.Dictionary(
            Type=pikepdf.Name.Page, MediaBox=[0, 0, round(width, 2), round(height, 2)],
            Resources=pikepdf.Dictionary(Font=resources), Contents=new.make_indirect(stream))
        links = [link for link in page.hyperlinks if link.get("uri")]
        if links:
            new_page.Annots = pikepdf.Array([new.make_indirect(pikepdf.Dictionary(
                Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link, Border=[0, 0, 0],
                Rect=[round(link["x0"], 1), round(height - link["bottom"], 1),
                      round(link["x1"], 1), round(height - link["top"], 1)],
                A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(link["uri"]))))
                for link in links])
        new.pages.append(pikepdf.Page(new_page))
    new.save(output_pdf, compress_streams=False,
             stream_decode_level=pikepdf.StreamDecodeLevel.none,
             object_stream_mode=pikepdf.ObjectStreamMode.generate)
