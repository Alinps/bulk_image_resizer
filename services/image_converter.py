
from pathlib import Path

from PIL import Image

from utils.file_utils import generate_unique_path
from utils.validators import (
    validate_output_format,
    validate_jpeg_quality,
)


def save_resized_image(
    image: Image.Image,
    output_directory: str | Path,
    original_filename: str,
    output_format: str,
    jpeg_quality: int = 85,
) -> Path:
    """
    Save a resized image in the selected format.

    Args:
        image: Resized Pillow image.
        output_directory: Destination directory.
        original_filename: Original image filename.
        output_format: JPEG or PNG.
        jpeg_quality: JPEG quality between 1 and 100.

    Returns:
        Path of the saved image.
    """
    output_directory = Path(output_directory)

    if not output_directory.is_dir():
        raise NotADirectoryError(
            f"Output directory does not exist: {output_directory}"
        )

    output_format = validate_output_format(output_format)
    jpeg_quality = validate_jpeg_quality(jpeg_quality)

    extension = ".jpg" if output_format == "JPEG" else ".png"

    original_stem = Path(original_filename).stem

    output_path = output_directory / f"{original_stem}{extension}"

    output_path = generate_unique_path(output_path)

    if output_format == "JPEG":
        if image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        ):
            rgba_image = image.convert("RGBA")

            background = Image.new(
                "RGB",
                rgba_image.size,
                (255, 255, 255),
            )

            background.paste(
                rgba_image,
                mask=rgba_image.getchannel("A"),
            )

            image_to_save = background

        else:
            image_to_save = image.convert("RGB")

        save_options = {
            "format": "JPEG",
            "quality": jpeg_quality,
            "optimize": True,
        }

    else:
        image_to_save = image.convert("RGBA") if (
            image.mode in ("RGBA", "LA")
            or (
                image.mode == "P"
                and "transparency" in image.info
            )
        ) else image.convert("RGB")

        save_options = {
            "format": "PNG",
            "optimize": True,
        }

    # Exclusive creation prevents accidental overwriting.
    with output_path.open("xb") as output_file:
        image_to_save.save(output_file, **save_options)

    return output_path
