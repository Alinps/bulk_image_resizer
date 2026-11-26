
from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".gif",
    ".tiff",
    ".tif",
    ".webp",
}


def discover_images(directory: str | Path) -> list[Path]:
    """
    Discover supported image files inside a directory.

    Args:
        directory: Directory containing image files.

    Returns:
        List of supported image file paths.
    """
    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    if not directory.is_dir():
        raise NotADirectoryError(
            f"Path is not a directory: {directory}"
        )

    image_files = [
        file_path
        for file_path in directory.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    return sorted(image_files)


def get_image_count(directory: str | Path) -> int:
    """
    Return the number of supported image files.

    Args:
        directory: Directory containing images.

    Returns:
        Number of discovered images.
    """
    return len(discover_images(directory))
