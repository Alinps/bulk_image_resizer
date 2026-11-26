
import pytest

from pathlib import Path

from utils.validators import (
    validate_input_directory,
    validate_output_directory,
    validate_dimensions,
    validate_output_format,
    validate_jpeg_quality,
)


def test_validate_input_directory(tmp_path):
    result = validate_input_directory(tmp_path)

    assert result == tmp_path


def test_input_directory_not_found(tmp_path):
    missing_path = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        validate_input_directory(missing_path)


def test_input_path_is_file(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("test")

    with pytest.raises(NotADirectoryError):
        validate_input_directory(file_path)


def test_validate_output_directory(tmp_path):
    output_path = tmp_path / "output"

    result = validate_output_directory(output_path)

    assert result == output_path
    assert output_path.exists()
    assert output_path.is_dir()


def test_validate_dimensions():
    result = validate_dimensions(800, 600)

    assert result == (800, 600)


@pytest.mark.parametrize(
    "width,height",
    [
        (0, 600),
        (800, 0),
        (-100, 600),
        (800, -100),
    ],
)
def test_invalid_dimensions(width, height):
    with pytest.raises(ValueError):
        validate_dimensions(width, height)


@pytest.mark.parametrize(
    "width,height",
    [
        ("800", 600),
        (800.5, 600),
        (True, 600),
        (800, False),
    ],
)
def test_invalid_dimension_types(width, height):
    with pytest.raises(TypeError):
        validate_dimensions(width, height)


@pytest.mark.parametrize(
    "image_format,expected",
    [
        ("JPEG", "JPEG"),
        ("jpeg", "JPEG"),
        ("jpg", "JPEG"),
        ("PNG", "PNG"),
        ("png", "PNG"),
    ],
)
def test_valid_output_formats(image_format, expected):
    assert validate_output_format(image_format) == expected


def test_invalid_output_format():
    with pytest.raises(ValueError):
        validate_output_format("WEBP")


def test_invalid_output_format_type():
    with pytest.raises(TypeError):
        validate_output_format(123)


def test_valid_jpeg_quality():
    assert validate_jpeg_quality(85) == 85


@pytest.mark.parametrize("quality", [1, 50, 85, 95, 100])
def test_valid_quality_values(quality):
    assert validate_jpeg_quality(quality) == quality


@pytest.mark.parametrize("quality", [0, -1, 101])
def test_invalid_quality(quality):
    with pytest.raises(ValueError):
        validate_jpeg_quality(quality)


@pytest.mark.parametrize("quality", ["85", 85.5, True])
def test_invalid_quality_type(quality):
    with pytest.raises(TypeError):
        validate_jpeg_quality(quality)
