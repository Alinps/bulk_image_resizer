
import pytest

from PIL import Image

from services.thumbnail_generator import generate_thumbnail


@pytest.mark.parametrize("quality", [0, 101, -10])
def test_invalid_jpeg_quality(tmp_path, quality):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (500, 500))

    with pytest.raises(ValueError):
        generate_thumbnail(
            source,
            output,
            200,
            200,
            output_format="JPEG",
            jpeg_quality=quality,
        )


def create_test_image(path, size, mode="RGB"):
    image = Image.new(mode, size, "red")
    image.save(path)


def test_generate_landscape_thumbnail(tmp_path):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1920, 1080))

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
    )

    with Image.open(result) as image:
        assert image.width <= 200
        assert image.height <= 200

        original_ratio = 1920 / 1080
        thumbnail_ratio = image.width / image.height

        assert thumbnail_ratio == pytest.approx(
            original_ratio,
            rel=0.01,
        )


def test_generate_portrait_thumbnail(tmp_path):
    source = tmp_path / "portrait.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1080, 1920))

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
    )

    with Image.open(result) as image:
        assert image.size == (112, 200)


def test_generate_square_thumbnail(tmp_path):
    source = tmp_path / "square.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1000, 1000))

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
    )

    with Image.open(result) as image:
        assert image.size == (200, 200)


def test_thumbnail_does_not_modify_original(tmp_path):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1920, 1080))

    original_size = source.stat().st_size

    generate_thumbnail(
        source,
        output,
        200,
        200,
    )

    assert source.exists()
    assert source.stat().st_size == original_size

    with Image.open(source) as image:
        assert image.size == (1920, 1080)


def test_thumbnail_output_format_png(tmp_path):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1000, 1000))

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
        "PNG",
    )

    with Image.open(result) as image:
        assert image.format == "PNG"


def test_thumbnail_output_format_jpeg(tmp_path):
    source = tmp_path / "photo.png"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1000, 1000))

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
        "JPEG",
    )

    with Image.open(result) as image:
        assert image.format == "JPEG"


def test_existing_thumbnail_not_overwritten(tmp_path):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1000, 1000))

    existing = output / "photo.jpg"
    existing.write_bytes(b"existing content")

    result = generate_thumbnail(
        source,
        output,
        200,
        200,
    )

    assert result.name == "photo_1.jpg"
    assert existing.read_bytes() == b"existing content"


def test_invalid_thumbnail_dimensions(tmp_path):
    source = tmp_path / "photo.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    create_test_image(source, (1000, 1000))

    with pytest.raises(ValueError):
        generate_thumbnail(
            source,
            output,
            0,
            200,
        )


def test_corrupted_source_image(tmp_path):
    source = tmp_path / "corrupted.jpg"
    output = tmp_path / "thumbnails"
    output.mkdir()

    source.write_bytes(b"invalid image data")

    with pytest.raises(ValueError):
        generate_thumbnail(
            source,
            output,
            200,
            200,
        )
