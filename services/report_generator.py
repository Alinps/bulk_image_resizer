
import csv
from pathlib import Path

from utils.file_utils import generate_unique_path


REPORT_FIELDS = [
    "File Name",
    "Original Dimensions",
    "New Dimensions",
    "Original Size",
    "New Size",
    "Status",
    "Error",
]


def format_file_size(size_bytes: int) -> str:
    """Convert a file size in bytes into a human-readable format."""

    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise ValueError("File size must be an integer.")

    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")

    size = float(size_bytes)
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if size < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(size)} {unit}"

            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} TB"


def generate_processing_report(
    records: list[dict],
    report_path: str | Path,
) -> Path:
    """
    Generate a CSV report containing image processing results.

    Each record should contain:
        file_name
        original_dimensions
        new_dimensions
        original_size
        new_size
        status
        error
    """

    report_path = Path(report_path)

    # Create the report directory if it does not exist.
    report_path.parent.mkdir(parents=True, exist_ok=True)

    # Generate a unique filename to prevent overwriting.
    output_path = generate_unique_path(report_path)

    with output_path.open(
        "x",
        newline="",
        encoding="utf-8",
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=REPORT_FIELDS,
        )

        writer.writeheader()

        for record in records:
            row = {
                "File Name": record.get("file_name", ""),
                "Original Dimensions": record.get(
                    "original_dimensions", ""
                ),
                "New Dimensions": record.get(
                    "new_dimensions", ""
                ),
                "Original Size": (
                    format_file_size(record["original_size"])
                    if record.get("original_size") is not None
                    else ""
                ),
                "New Size": (
                    format_file_size(record["new_size"])
                    if record.get("new_size") is not None
                    else ""
                ),
                "Status": record.get("status", ""),
                "Error": record.get("error", ""),
            }

            writer.writerow(row)

    return output_path
