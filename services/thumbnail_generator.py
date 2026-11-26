
from pathlib import Path

from PIL import Image, ImageOps

from utils.file_utils import generate_unique_path
from utils.validators import (
    validate_dimensions,
    validate_output_format,
     validate_jpeg_quality,
)


def generate_thumbnail(
    image_path: str | Path,
    output_directory: str | Path,
    thumbnail_width: int,
    thumbnail_height: int,
    output_format: str = "JPEG",
    jpeg_quality: int = 85,
) -> Path:
    """
    Generate and save a thumbnail without modifying the source image.

    Args:
        image_path: Original image path.
        output_directory: Thumbnail destination.
        thumbnail_width: Maximum thumbnail width.
        thumbnail_height: Maximum thumbnail height.
        output_format: JPEG or PNG.
        jpeg_quality: JPEG quality.

    Returns:
        Saved thumbnail path.
    """
    image_path = Path(image_path)
    output_directory = Path(output_directory)

    validate_dimensions(
        thumbnail_width,
        thumbnail_height,
    )

    output_format = validate_output_format(output_format)


    if output_format == "JPEG":
        jpeg_quality = validate_jpeg_quality(jpeg_quality)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    if not output_directory.is_dir():
        raise NotADirectoryError(
            f"Thumbnail directory does not exist: {output_directory}"
        )

    extension = ".jpg" if output_format == "JPEG" else ".png"

    try:
        with Image.open(image_path) as source:
            source.load()

            image = ImageOps.exif_transpose(source)

            # Work on an independent copy.
            thumbnail = image.copy()

            # Resize while maintaining aspect ratio.
            thumbnail.thumbnail(
                (thumbnail_width, thumbnail_height),
                Image.Resampling.LANCZOS,
            )

            output_path = output_directory / (
                f"{image_path.stem}{extension}"
            )

            output_path = generate_unique_path(output_path)

            if output_format == "JPEG":
                if thumbnail.mode in ("RGBA", "LA") or (
                    thumbnail.mode == "P"
                    and "transparency" in thumbnail.info
                ):
                    rgba_image = thumbnail.convert("RGBA")

                    background = Image.new(
                        "RGB",
                        rgba_image.size,
                        (255, 255, 255),
                    )

                    background.paste(
                        rgba_image,
                        mask=rgba_image.getchannel("A"),
                    )

                    thumbnail = background

                else:
                    thumbnail = thumbnail.convert("RGB")

                save_options = {
                    "format": "JPEG",
                    "quality": jpeg_quality,
                    "optimize": True,
                }

            else:
                if (
                    thumbnail.mode in ("RGBA", "LA")
                    or (
                        thumbnail.mode == "P"
                        and "transparency" in thumbnail.info
                    )
                ):
                    thumbnail = thumbnail.convert("RGBA")
                else:
                    thumbnail = thumbnail.convert("RGB")

                save_options = {
                    "format": "PNG",
                    "optimize": True,
                }

            with output_path.open("xb") as output_file:
                thumbnail.save(output_file, **save_options)

            return output_path

    except (OSError, ValueError) as error:
        raise ValueError(
            f"Unable to generate thumbnail: {image_path.name}"
        ) from error
