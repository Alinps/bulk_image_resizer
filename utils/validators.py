
from pathlib import Path


SUPPORTED_FORMATS = {"JPEG", "PNG"}


def validate_input_directory(directory: str | Path) -> Path:
    """
    Validate the input directory.

    Args:
        directory: Input directory path.

    Returns:
        Validated Path object.

    Raises:
        FileNotFoundError: If directory does not exist.
        NotADirectoryError: If path is not a directory.
    """
    path = Path(directory).expanduser().resolve()

    if not path.exists():
        raise FileNotFoundError(
            f"Input directory does not exist: {path}"
        )

    if not path.is_dir():
        raise NotADirectoryError(
            f"Input path is not a directory: {path}"
        )

    return path


def validate_output_directory(directory: str | Path) -> Path:
    """
    Create the output directory if it does not exist.

    Args:
        directory: Output directory path.

    Returns:
        Validated Path object.
    """
    path = Path(directory).expanduser().resolve()

    path.mkdir(parents=True, exist_ok=True)

    if not path.is_dir():
        raise NotADirectoryError(
            f"Output path is not a directory: {path}"
        )

    return path


def validate_dimensions(
    width: int,
    height: int
) -> tuple[int, int]:
    """
    Validate target image dimensions.

    Args:
        width: Desired image width.
        height: Desired image height.

    Returns:
        Validated width and height.

    Raises:
        TypeError: If dimensions are not integers.
        ValueError: If dimensions are not positive.
    """
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("Width must be an integer.")

    if isinstance(height, bool) or not isinstance(height, int):
        raise TypeError("Height must be an integer.")

    if width <= 0:
        raise ValueError("Width must be greater than zero.")

    if height <= 0:
        raise ValueError("Height must be greater than zero.")

    return width, height


def validate_output_format(image_format: str) -> str:
    """
    Validate the requested output format.

    Args:
        image_format: Requested image format.

    Returns:
        Normalized image format.

    Raises:
        ValueError: If format is unsupported.
    """
    if not isinstance(image_format, str):
        raise TypeError("Image format must be a string.")

    image_format = image_format.strip().upper()

    if image_format == "JPG":
        image_format = "JPEG"

    if image_format not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {image_format}. "
            "Choose JPEG or PNG."
        )

    return image_format


def validate_jpeg_quality(quality: int) -> int:
    """
    Validate JPEG image quality.

    Args:
        quality: JPEG quality value.

    Returns:
        Validated quality.

    Raises:
        TypeError: If quality is not an integer.
        ValueError: If quality is outside 1-100.
    """
    if isinstance(quality, bool) or not isinstance(quality, int):
        raise TypeError("JPEG quality must be an integer.")

    if not 1 <= quality <= 100:
        raise ValueError(
            "JPEG quality must be between 1 and 100."
        )

    return quality
