
from pathlib import Path


def generate_unique_path(file_path: str | Path) -> Path:
    """
    Generate a unique file path without overwriting existing files.

    Example:
        photo.jpg
        photo_1.jpg
        photo_2.jpg

    Args:
        file_path: Desired output file path.

    Returns:
        Available file path.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        return file_path

    counter = 1

    while True:
        new_name = (
            f"{file_path.stem}_{counter}"
            f"{file_path.suffix}"
        )

        new_path = file_path.with_name(new_name)

        if not new_path.exists():
            return new_path

        counter += 1
