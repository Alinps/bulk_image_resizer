
import csv

import pytest

from services.report_generator import (
    format_file_size,
    generate_processing_report,
)


def test_format_file_size_bytes():
    assert format_file_size(500) == "500 B"


def test_format_file_size_kilobytes():
    assert format_file_size(1024) == "1.00 KB"


def test_format_file_size_megabytes():
    assert format_file_size(1048576) == "1.00 MB"


def test_format_file_size_invalid_value():
    with pytest.raises(ValueError):
        format_file_size(-100)


def test_format_file_size_invalid_type():
    with pytest.raises(ValueError):
        format_file_size("1000")


def test_generate_processing_report(tmp_path):
    records = [
        {
            "file_name": "photo.jpg",
            "original_dimensions": "1920x1080",
            "new_dimensions": "800x450",
            "original_size": 2500000,
            "new_size": 350000,
            "status": "Success",
            "error": "",
        }
    ]

    report_path = tmp_path / "reports" / "report.csv"

    result = generate_processing_report(
        records,
        report_path,
    )

    assert result.exists()
    assert result.suffix == ".csv"


def test_report_contains_correct_data(tmp_path):
    records = [
        {
            "file_name": "photo.jpg",
            "original_dimensions": "1920x1080",
            "new_dimensions": "800x450",
            "original_size": 2500000,
            "new_size": 350000,
            "status": "Success",
            "error": "",
        }
    ]

    report_path = tmp_path / "report.csv"

    result = generate_processing_report(
        records,
        report_path,
    )

    with result.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:

        reader = csv.DictReader(csv_file)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["File Name"] == "photo.jpg"
    assert rows[0]["Original Dimensions"] == "1920x1080"
    assert rows[0]["New Dimensions"] == "800x450"
    assert rows[0]["Status"] == "Success"


def test_report_contains_failed_image(tmp_path):
    records = [
        {
            "file_name": "broken.jpg",
            "original_dimensions": "",
            "new_dimensions": "",
            "original_size": 0,
            "new_size": None,
            "status": "Failed",
            "error": "Corrupted image",
        }
    ]

    result = generate_processing_report(
        records,
        tmp_path / "report.csv",
    )

    with result.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:

        rows = list(csv.DictReader(csv_file))

    assert rows[0]["Status"] == "Failed"
    assert rows[0]["Error"] == "Corrupted image"


def test_existing_report_not_overwritten(tmp_path):
    report_path = tmp_path / "report.csv"
    report_path.write_text("Existing report", encoding="utf-8")

    result = generate_processing_report(
        [],
        report_path,
    )

    assert result.name == "report_1.csv"
    assert report_path.read_text(encoding="utf-8") == "Existing report"


def test_empty_report(tmp_path):
    result = generate_processing_report(
        [],
        tmp_path / "empty_report.csv",
    )

    with result.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as csv_file:

        reader = csv.reader(csv_file)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0][0] == "File Name"
