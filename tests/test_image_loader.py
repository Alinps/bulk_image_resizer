
import pytest

from services.image_loader import (
    discover_images,
    get_image_count,
)


def test_discover_supported_images(tmp_path):
    filenames = [
        "photo1.jpg",
        "photo2.png",
        "photo3.jpeg",
        "photo4.webp",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    result = discover_images(tmp_path)

    assert len(result) == 4


def test_ignore_unsupported_files(tmp_path):
    filenames = [
        "photo.jpg",
        "document.pdf",
        "data.csv",
        "script.py",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    result = discover_images(tmp_path)

    assert len(result) == 1
    assert result[0].name == "photo.jpg"


def test_case_insensitive_extensions(tmp_path):
    filenames = [
        "photo.JPG",
        "photo.PNG",
        "photo.JPEG",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    result = discover_images(tmp_path)

    assert len(result) == 3


def test_ignore_directories(tmp_path):
    (tmp_path / "images").mkdir()
    (tmp_path / "photo.jpg").touch()

    result = discover_images(tmp_path)

    assert len(result) == 1
    assert result[0].name == "photo.jpg"


def test_empty_directory(tmp_path):
    result = discover_images(tmp_path)

    assert result == []


def test_nonexistent_directory(tmp_path):
    missing_directory = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        discover_images(missing_directory)


def test_path_is_file(tmp_path):
    file_path = tmp_path / "photo.jpg"
    file_path.touch()

    with pytest.raises(NotADirectoryError):
        discover_images(file_path)


def test_get_image_count(tmp_path):
    (tmp_path / "photo1.jpg").touch()
    (tmp_path / "photo2.png").touch()
    (tmp_path / "document.pdf").touch()

    result = get_image_count(tmp_path)

    assert result == 2


def test_supported_extensions_are_sorted(tmp_path):
    filenames = [
        "zebra.png",
        "apple.jpg",
        "mango.webp",
    ]

    for filename in filenames:
        (tmp_path / filename).touch()

    result = discover_images(tmp_path)

    assert [file.name for file in result] == [
        "apple.jpg",
        "mango.webp",
        "zebra.png",
    ]
