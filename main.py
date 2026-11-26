
import argparse
from pathlib import Path

from services.image_loader import discover_images
from services.image_resizer import resize_image
from services.image_converter import save_resized_image
from services.thumbnail_generator import generate_thumbnail
from services.report_generator import generate_processing_report

from utils.validators import (
    validate_input_directory,
    validate_output_directory,
    validate_dimensions,
    validate_output_format,
    validate_jpeg_quality,
)

from utils.logger import configure_logger



def get_directory_input(message: str) -> Path:
    """Ask the user for a directory path and validate it."""

    while True:
        directory = input(message).strip()

        try:
            return validate_input_directory(directory)
        except (FileNotFoundError, NotADirectoryError) as error:
            print(f"Invalid directory: {error}")
            print("Please try again.\n")


def get_positive_integer(message: str) -> int:
    """Ask the user for a positive integer."""

    while True:
        value = input(message).strip()

        try:
            number = int(value)
            validate_dimensions(number, 1)
            return number

        except ValueError as error:
            print(f"Invalid input: {error}")
            print("Please enter a positive integer.\n")


def get_output_format() -> str:
    """Ask the user to select an output format."""

    while True:
        print("\nSelect output format:")
        print("1. JPEG")
        print("2. PNG")

        choice = input("Enter your choice (1-2): ").strip()

        if choice == "1":
            return "JPEG"

        if choice == "2":
            return "PNG"

        print("Invalid choice. Please select 1 or 2.\n")


def get_jpeg_quality() -> int:
    """Ask the user for JPEG quality."""

    while True:
        value = input("Enter JPEG quality (1-100): ").strip()

        try:
            quality = int(value)
            return validate_jpeg_quality(quality)

        except ValueError as error:
            print(f"Invalid quality: {error}")
            print("Please enter a value between 1 and 100.\n")


def ask_yes_no(message: str) -> bool:
    """Ask the user a yes/no question."""

    while True:
        answer = input(message).strip().lower()

        if answer in ("yes", "y"):
            return True

        if answer in ("no", "n"):
            return False

        print("Please enter yes or no.\n")


def process_single_image(
    image_path: Path,
    output_directory: Path,
    target_width: int,
    target_height: int,
    output_format: str,
    jpeg_quality: int,
    generate_thumbnails: bool = False,
    thumbnail_directory: Path | None = None,
    thumbnail_width: int = 200,
    thumbnail_height: int = 200,
) -> dict:
    """Process one image and return its processing record."""

    logger = configure_logger()

    original_size = image_path.stat().st_size

    record = {
        "file_name": image_path.name,
        "original_dimensions": "",
        "new_dimensions": "",
        "original_size": original_size,
        "new_size": None,
        "status": "Failed",
        "error": "",
    }

    resized_image = None

    try:
        # Resize the source image.
        resized_image, original_dimensions = resize_image(
            image_path,
            target_width,
            target_height,
        )

        record["original_dimensions"] = (
            f"{original_dimensions[0]}x{original_dimensions[1]}"
        )

        # Save the resized image.
        output_path = save_resized_image(
            resized_image,
            output_directory,
            image_path.name,
            output_format,
            jpeg_quality,
        )

        record["new_dimensions"] = (
            f"{resized_image.width}x{resized_image.height}"
        )

        record["new_size"] = output_path.stat().st_size
        record["status"] = "Success"

        logger.info("Successfully processed: %s", image_path.name)

        # Generate an optional thumbnail.
        if generate_thumbnails and thumbnail_directory is not None:
            try:
                generate_thumbnail(
                    image_path,
                    thumbnail_directory,
                    thumbnail_width,
                    thumbnail_height,
                    output_format,
                    jpeg_quality,
                )

                logger.info(
                    "Thumbnail generated for: %s",
                    image_path.name,
                )

            except Exception as error:
                record["error"] = (
                    f"Thumbnail generation failed: {error}"
                )

                logger.exception(
                    "Thumbnail generation failed for: %s",
                    image_path.name,
                )

    except Exception as error:
        record["error"] = str(error)

        logger.exception(
            "Failed to process image: %s",
            image_path.name,
        )

    finally:
        if resized_image is not None:
            resized_image.close()

    return record



def main() -> None:
    """Run the interactive bulk image resizing application."""

    logger = configure_logger()

    print("\n" + "=" * 55)
    print("              BULK IMAGE RESIZER")
    print("=" * 55)

    try:
        # Step 1: Get input directory.
        input_directory = get_directory_input(
            "\nEnter the input directory path: "
        )

        # Step 2: Get output directory.
        while True:
            output_path = input(
                "Enter the output directory path: "
            ).strip()

            if not output_path:
                print("Output directory cannot be empty.\n")
                continue

            resolved_input = input_directory.expanduser().resolve()
            resolved_output = Path(output_path).expanduser().resolve()

            if (
                resolved_output == resolved_input
                or resolved_input in resolved_output.parents
            ):
                print(
                    "Output directory cannot be the input directory "
                    "or a directory inside it.\n"
                )
                continue

            break

        output_directory = validate_output_directory(output_path)

        # Step 3: Get target dimensions.
        print("\n--- RESIZE SETTINGS ---")

        target_width = get_positive_integer(
            "Enter target image width: "
        )

        target_height = get_positive_integer(
            "Enter target image height: "
        )

        # Step 4: Get output format.
        output_format = get_output_format()

        # Step 5: Get JPEG quality.
        jpeg_quality = 85

        if output_format == "JPEG":
            jpeg_quality = get_jpeg_quality()

        # Step 6: Ask about thumbnails.
        generate_thumbnails = ask_yes_no(
            "\nDo you want to generate thumbnails? (yes/no): "
        )

        thumbnail_directory = None
        thumbnail_width = 200
        thumbnail_height = 200

        if generate_thumbnails:
            thumbnail_width = get_positive_integer(
                "Enter thumbnail width: "
            )

            thumbnail_height = get_positive_integer(
                "Enter thumbnail height: "
            )

            thumbnail_directory = (
                output_directory / "thumbnails"
            )

            thumbnail_directory.mkdir(
                parents=True,
                exist_ok=True,
            )

        # Step 7: Discover images.
        image_files = discover_images(input_directory)

        print("\n" + "=" * 55)
        print("                 PROCESSING IMAGES")
        print("=" * 55)

        print(f"Images discovered: {len(image_files)}")

        if not image_files:
            print("\nNo supported images found.")

        # Step 8: Process images.
        records = []

        for index, image_path in enumerate(
            image_files,
            start=1,
        ):
            print(
                f"\n[{index}/{len(image_files)}] "
                f"Processing: {image_path.name}"
            )

            record = process_single_image(
                image_path=image_path,
                output_directory=output_directory,
                target_width=target_width,
                target_height=target_height,
                output_format=output_format,
                jpeg_quality=jpeg_quality,
                generate_thumbnails=generate_thumbnails,
                thumbnail_directory=thumbnail_directory,
                thumbnail_width=thumbnail_width,
                thumbnail_height=thumbnail_height,
            )

            records.append(record)

            print(f"Status: {record['status']}")

            if record["error"]:
                print(f"Details: {record['error']}")

        # Step 9: Generate processing report.
        report_path = (
            output_directory
            / "reports"
            / "processing_report.csv"
        )

        generated_report = generate_processing_report(
            records,
            report_path,
        )

        # Step 10: Display summary.
        successful = sum(
            record["status"] == "Success"
            for record in records
        )

        failed = len(records) - successful

        print("\n" + "=" * 55)
        print("                 PROCESSING SUMMARY")
        print("=" * 55)

        print(f"Total images : {len(records)}")
        print(f"Successful   : {successful}")
        print(f"Failed       : {failed}")
        print(f"\nReport       : {generated_report}")

        if thumbnail_directory:
            print(f"Thumbnails   : {thumbnail_directory}")

        print("=" * 55)

        logger.info(
            "Processing completed. Successful: %d, Failed: %d",
            successful,
            failed,
        )

    except (OSError, ValueError) as error:
        print(f"\nApplication error: {error}")
        logger.exception("Application execution failed.")


if __name__ == "__main__":
    main()
