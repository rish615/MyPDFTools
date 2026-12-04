from pdf_tools.image_engine import to_rgb
from PIL import Image


def images_to_pdf(image_paths, output_path):
    """
    Combines the images into one PDF, one image per page. Transparent images
    get a white background (not black) and phone photos keep their upright
    orientation.
    """
    images = []

    for path in image_paths:
        with Image.open(path) as opened:
            images.append(to_rgb(opened))

    first = images.pop(0)

    first.save(
        output_path,
        format="PDF",
        save_all=True,
        append_images=images,
    )
