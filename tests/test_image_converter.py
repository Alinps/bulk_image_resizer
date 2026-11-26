
import pytest

from PIL import Image

from services.image_converter import save_resized_image


def create_image(path, size=(800, 600), mode="RGB"):
    image = Image.new(mode, size, "red")
    image.save(path)


def test_save_as_jpeg(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGB", (800, 600), "red")

    result = save_resized_image(
        image,
        output,
        "photo.png",
        "JPEG",
        85,
    )

    assert result.exists()
    assert result.suffix == ".jpg"

    with Image.open(result) as saved:
        assert saved.format == "JPEG"


def test_save_as_png(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGB", (800, 600), "blue")

    result = save_resized_image(
        image,
        output,
        "photo.jpg",
        "PNG",
    )

    assert result.exists()
    assert result.suffix == ".png"

    with Image.open(result) as saved:
        assert saved.format == "PNG"


def test_jpeg_quality(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGB", (800, 600), "red")

    result = save_resized_image(
        image,
        output,
        "photo.jpg",
        "JPEG",
        95,
    )

    assert result.exists()


def test_transparent_png_to_jpeg(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGBA", (100, 100), (255, 0, 0, 0))

    result = save_resized_image(
        image,
        output,
        "transparent.png",
        "JPEG",
    )

    with Image.open(result) as saved:
        assert saved.mode == "RGB"
        assert saved.getpixel((50, 50)) == (255, 255, 255)


def test_preserve_png_transparency(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGBA", (100, 100), (255, 0, 0, 0))

    result = save_resized_image(
        image,
        output,
        "transparent.png",
        "PNG",
    )

    with Image.open(result) as saved:
        assert saved.mode == "RGBA"
        assert saved.getpixel((50, 50))[3] == 0


def test_existing_filename_not_overwritten(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    existing_file = output / "photo.jpg"
    existing_file.write_bytes(b"original content")

    image = Image.new("RGB", (100, 100), "red")

    result = save_resized_image(
        image,
        output,
        "photo.png",
        "JPEG",
    )

    assert result.name == "photo_1.jpg"
    assert existing_file.read_bytes() == b"original content"


def test_multiple_filename_collisions(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    (output / "photo.jpg").touch()
    (output / "photo_1.jpg").touch()

    image = Image.new("RGB", (100, 100), "red")

    result = save_resized_image(
        image,
        output,
        "photo.png",
        "JPEG",
    )

    assert result.name == "photo_2.jpg"


def test_invalid_format(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGB", (100, 100))

    with pytest.raises(ValueError):
        save_resized_image(
            image,
            output,
            "photo.jpg",
            "WEBP",
        )


def test_invalid_jpeg_quality(tmp_path):
    output = tmp_path / "output"
    output.mkdir()

    image = Image.new("RGB", (100, 100))

    with pytest.raises(ValueError):
        save_resized_image(
            image,
            output,
            "photo.jpg",
            "JPEG",
            150,
        )
