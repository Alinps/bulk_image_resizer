
import pytest

from PIL import Image

from services.image_resizer import resize_image


def create_test_image(path, size, color="red"):
    image = Image.new("RGB", size, color)
    image.save(path)


def test_resize_landscape_image(tmp_path):
    image_path = tmp_path / "landscape.jpg"

    create_test_image(image_path, (1920, 1080))

    resized, original = resize_image(
        image_path,
        800,
        800,
    )

    assert original == (1920, 1080)
    assert resized.size == (800, 450)


def test_resize_portrait_image(tmp_path):
    image_path = tmp_path / "portrait.jpg"

    create_test_image(image_path, (1080, 1920))

    resized, original = resize_image(
        image_path,
        800,
        800,
    )

    assert original == (1080, 1920)
    assert resized.size == (450, 800)


def test_resize_square_image(tmp_path):
    image_path = tmp_path / "square.png"

    create_test_image(image_path, (1000, 1000))

    resized, original = resize_image(
        image_path,
        800,
        800,
    )

    assert original == (1000, 1000)
    assert resized.size == (800, 800)


def test_resize_preserves_aspect_ratio(tmp_path):
    image_path = tmp_path / "photo.jpg"

    create_test_image(image_path, (1600, 900))

    resized, original = resize_image(
        image_path,
        500,
        500,
    )

    original_ratio = original[0] / original[1]
    resized_ratio = resized.width / resized.height

    assert original_ratio == pytest.approx(
        resized_ratio,
        rel=0.001,
    )


def test_output_does_not_exceed_target_dimensions(tmp_path):
    image_path = tmp_path / "photo.jpg"

    create_test_image(image_path, (2000, 1500))

    resized, _ = resize_image(
        image_path,
        800,
        600,
    )

    assert resized.width <= 800
    assert resized.height <= 600


def test_original_image_remains_unchanged(tmp_path):
    image_path = tmp_path / "original.jpg"

    create_test_image(image_path, (1920, 1080))

    original_size = image_path.stat().st_size

    resize_image(image_path, 800, 800)

    assert image_path.exists()
    assert image_path.stat().st_size == original_size

    with Image.open(image_path) as image:
        assert image.size == (1920, 1080)


def test_missing_image(tmp_path):
    image_path = tmp_path / "missing.jpg"

    with pytest.raises(FileNotFoundError):
        resize_image(image_path, 800, 800)


@pytest.mark.parametrize(
    "width,height",
    [
        (0, 800),
        (800, 0),
        (-100, 800),
        (800, -100),
    ],
)
def test_invalid_dimensions(tmp_path, width, height):
    image_path = tmp_path / "photo.jpg"

    create_test_image(image_path, (1000, 1000))

    with pytest.raises(ValueError):
        resize_image(image_path, width, height)


def test_corrupted_image(tmp_path):
    image_path = tmp_path / "corrupted.jpg"

    image_path.write_bytes(b"This is not a valid image")

    with pytest.raises(ValueError):
        resize_image(image_path, 800, 800)
