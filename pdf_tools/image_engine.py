from PIL import Image, ImageOps
import io
import os


def to_rgb(image):
    """
    Returns an RGB copy of the image that is ready for JPEG/PDF output.

    - Applies the photo's EXIF rotation, so phone pictures are not sideways.
    - Puts transparent PNG/GIF/WebP areas on a WHITE background. A plain
      .convert("RGB") turns transparency into solid black.
    """
    image = ImageOps.exif_transpose(image)

    has_alpha = image.mode in ("RGBA", "LA") or (
        image.mode == "P" and "transparency" in image.info
    )

    if has_alpha:
        rgba = image.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.getchannel("A"))
        return background

    return image.convert("RGB")


def _encode(image, quality):
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality, optimize=True)
    return buffer.getvalue()


def _best_quality_under(image, target_bytes):
    """
    Binary-searches the JPEG quality and returns the HIGHEST-quality encoding
    that is still at or below target_bytes, or None if even the lowest
    quality is too big.
    """
    low, high = 5, 95
    best = None

    while low <= high:
        quality = (low + high) // 2
        data = _encode(image, quality)

        if len(data) <= target_bytes:
            best = data
            low = quality + 1
        else:
            high = quality - 1

    return best


def compress_image_to_target(input_path, output_path, target_kb):
    """
    Saves a JPEG that is AT OR BELOW target_kb (form portals reject files that
    are even slightly over the limit). It first lowers the JPEG quality, and
    if that is not enough it also shrinks the picture's dimensions step by step.
    """
    target_bytes = int(target_kb * 1024)

    with Image.open(input_path) as opened:
        image = to_rgb(opened)

    data = None
    candidate = image
    scale = 1.0

    for _ in range(30):
        data = _best_quality_under(candidate, target_bytes)

        if data is not None:
            break

        # Still too big at the lowest quality: shrink the picture and retry.
        # Always resize from the original so detail is not lost twice.
        scale *= 0.85
        new_size = (
            max(1, int(image.width * scale)),
            max(1, int(image.height * scale)),
        )

        if min(new_size) < 16:
            break

        candidate = image.resize(new_size, Image.LANCZOS)

    if data is None:
        # Could not reach the target even at the smallest size; return the
        # smallest file we can make rather than failing.
        data = _encode(candidate, 5)

    with open(output_path, "wb") as f:
        f.write(data)

    return os.path.getsize(output_path)
