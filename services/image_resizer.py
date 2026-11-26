
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError


def resize_image(
    image_path: str | Path,
    target_width: int,
    target_height: int,
) -> tuple[Image.Image, tuple[int, int]]:
    """
    Open and resize an image while maintaining its aspect ratio.

    Args:
        image_path: Path to the original image.
        target_width: Maximum permitted output width.
        target_height: Maximum permitted output height.

    Returns:
        A tuple containing:
        - Resized Pillow image.
        - Original image dimensions.

    Raises:
        FileNotFoundError: If image does not exist.
        ValueError: If dimensions are invalid or image is corrupted.
    """
    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    if not image_path.is_file():
        raise ValueError(
            f"Image path is not a file: {image_path}"
        )

    if (
        isinstance(target_width, bool)
        or not isinstance(target_width, int)
        or isinstance(target_height, bool)
        or not isinstance(target_height, int)
    ):
        raise TypeError("Target dimensions must be integers.")

    if target_width <= 0 or target_height <= 0:
        raise ValueError(
            "Target dimensions must be greater than zero."
        )

    try:
        with Image.open(image_path) as image:
            image.load()

            # Correct orientation based on EXIF metadata.
            image = ImageOps.exif_transpose(image)

            original_dimensions = image.size

            # Resize while maintaining aspect ratio.
            resized_image = ImageOps.contain(
                image,
                (target_width, target_height),
                method=Image.Resampling.LANCZOS,
            )

            return resized_image, original_dimensions

    except (UnidentifiedImageError, OSError) as error:
        raise ValueError(
            f"Unable to process image: {image_path.name}"
        ) from error
