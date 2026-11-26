
import csv

import pytest
from PIL import Image

import main as app


def create_test_image(path, size=(1000, 500), mode="RGB"):
    """Create a sample image for integration testing."""

    image = Image.new(mode, size, "red")
    image.save(path)


def test_main_successful_processing_with_thumbnails(
    tmp_path,
    monkeypatch,
):
    """Test the complete interactive workflow with thumbnails."""

    input_directory = tmp_path / "input_images"
    output_directory = tmp_path / "output_images"

    input_directory.mkdir()

    create_test_image(
        input_directory / "photo.jpg",
        (1000, 500),
    )

    # Run tests inside a temporary working directory.
    monkeypatch.chdir(tmp_path)

    # Simulate interactive user responses.
    user_inputs = iter([
        str(input_directory),
        str(output_directory),
        "200",
        "200",
        "1",       # JPEG
        "85",      # JPEG quality
        "yes",     # Generate thumbnails
        "100",     # Thumbnail width
        "100",     # Thumbnail height
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(user_inputs),
    )

    app.main()

    # Verify resized image.
    resized_image = output_directory / "photo.jpg"
    assert resized_image.exists()

    with Image.open(resized_image) as image:
        assert image.size == (200, 100)

    # Verify thumbnail.
    thumbnail = output_directory / "thumbnails" / "photo.jpg"
    assert thumbnail.exists()

    with Image.open(thumbnail) as image:
        assert image.size == (100, 50)

    # Verify CSV report.
    report = (
        output_directory
        / "reports"
        / "processing_report.csv"
    )

    assert report.exists()

    with report.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        records = list(csv.DictReader(csv_file))

    assert len(records) == 1
    assert records[0]["File Name"] == "photo.jpg"
    assert records[0]["Status"] == "Success"


def test_main_continues_after_corrupted_image(
    tmp_path,
    monkeypatch,
):
    """Verify that a corrupted image does not stop processing."""

    input_directory = tmp_path / "input_images"
    output_directory = tmp_path / "output_images"

    input_directory.mkdir()

    # Create one valid image.
    create_test_image(input_directory / "photo.jpg")

    # Create one corrupted image.
    corrupted_image = input_directory / "broken.jpg"
    corrupted_image.write_bytes(b"This is not a valid image")

    monkeypatch.chdir(tmp_path)

    user_inputs = iter([
        str(input_directory),
        str(output_directory),
        "200",
        "200",
        "1",       # JPEG
        "85",      # JPEG quality
        "no",      # No thumbnails
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(user_inputs),
    )

    app.main()

    # Valid image should be processed.
    assert (output_directory / "photo.jpg").exists()

    # Corrupted image should not produce an output.
    assert not (output_directory / "broken.jpg").exists()

    # Both records should appear in the report.
    report = (
        output_directory
        / "reports"
        / "processing_report.csv"
    )

    with report.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        records = list(csv.DictReader(csv_file))

    assert len(records) == 2

    status_by_filename = {
        record["File Name"]: record["Status"]
        for record in records
    }

    assert status_by_filename["photo.jpg"] == "Success"
    assert status_by_filename["broken.jpg"] == "Failed"


def test_main_with_empty_input_directory(
    tmp_path,
    monkeypatch,
):
    """Verify application behavior when no images are found."""

    input_directory = tmp_path / "empty_images"
    output_directory = tmp_path / "output_images"

    input_directory.mkdir()

    monkeypatch.chdir(tmp_path)

    user_inputs = iter([
        str(input_directory),
        str(output_directory),
        "800",
        "600",
        "2",       # PNG
        "no",      # No thumbnails
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(user_inputs),
    )

    app.main()

    report = (
        output_directory
        / "reports"
        / "processing_report.csv"
    )

    assert report.exists()

    with report.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        records = list(csv.DictReader(csv_file))

    assert records == []


def test_main_rejects_output_inside_input(
    tmp_path,
    monkeypatch,
):
    """Verify that output cannot be inside the input directory."""

    input_directory = tmp_path / "input_images"
    output_directory = input_directory / "output"

    input_directory.mkdir()

    monkeypatch.chdir(tmp_path)

    user_inputs = iter([
        str(input_directory),
        str(output_directory),
        str(tmp_path / "valid_output"),
        "800",
        "600",
        "2",
        "no",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda _: next(user_inputs),
    )

    app.main()

    assert not output_directory.exists()
