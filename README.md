
# Bulk Image Resizer

A Python-based command-line application that interactively resizes and converts multiple images in bulk while preserving their aspect ratios.

The application supports JPEG and PNG output formats, optional thumbnail generation, automatic file naming to prevent overwrites, and CSV processing reports.

## Features

- Bulk image processing.
- Interactive user input.
- Image resizing with aspect ratio preservation.
- JPEG and PNG output formats.
- Configurable JPEG quality.
- Optional thumbnail generation.
- PNG transparency preservation.
- Automatic filename collision handling.
- Original images remain unchanged.
- Corrupted image handling.
- CSV processing reports.
- Application logging.
- Input validation and exception handling.

## Technologies Used

- Python
- Pillow
- pathlib
- CSV
- Logging
- Pytest

## Project Structure

```text
bulk_image_resizer/
│
├── config/
│
├── services/
│   ├── image_loader.py
│   ├── image_resizer.py
│   ├── image_converter.py
│   ├── thumbnail_generator.py
│   └── report_generator.py
│
├── utils/
│   ├── validators.py
│   ├── file_utils.py
│   └── logger.py
│
├── tests/
│   ├── test_validators.py
│   ├── test_image_loader.py
│   ├── test_image_resizer.py
│   ├── test_image_converter.py
│   ├── test_thumbnail_generator.py
│   ├── test_report_generator.py
│   └── test_main.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Requirements

- Python 3.10 or later.
- pip
- Virtual environment support.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Alinps/bulk_file_renamer
```

### 2. Navigate to the project directory

```bash
cd bulk_image_resizer
```

### 3. Create a virtual environment

```bash
python3 -m venv .venv
```

### 4. Activate the virtual environment

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

Start the application:

```bash
python main.py
```

The application interactively asks for:

1. Input directory.
2. Output directory.
3. Target image width.
4. Target image height.
5. Output format (JPEG or PNG).
6. JPEG quality, when JPEG is selected.
7. Whether thumbnails should be generated.
8. Thumbnail dimensions, when enabled.

### Example interaction

```text
=======================================================
              BULK IMAGE RESIZER
=======================================================

Enter the input directory path: ./sample_images
Enter the output directory path: ./resized_images

--- RESIZE SETTINGS ---

Enter target image width: 800
Enter target image height: 600

Select output format:
1. JPEG
2. PNG

Enter your choice (1-2): 1

Enter JPEG quality (1-100): 85

Do you want to generate thumbnails? (yes/no): yes

Enter thumbnail width: 200
Enter thumbnail height: 200

```

The application then processes the discovered images and displays a summary.

## Supported Image Formats

The application discovers image files using supported file extensions.

Supported input extensions:

- JPG
- JPEG
- PNG
- BMP
- GIF
- TIFF
- TIF
- WEBP

Supported output formats:

- JPEG
- PNG

## Output

Generated files are stored in the selected output directory.

Example:

```text
resized_images/
│
├── photo1.jpg
├── photo2.jpg
│
├── thumbnails/
│   ├── photo1.jpg
│   └── photo2.jpg
│
└── reports/
    └── processing_report.csv
```

The application also creates:

```text
logs/
└── application.log
```

## Processing Report

A CSV report is generated after processing.

It contains:

| Column | Description |
|---|---|
| File Name | Original image filename |
| Original Dimensions | Original image dimensions |
| New Dimensions | Resized image dimensions |
| Original Size | Original file size |
| New Size | Resized file size |
| Status | Success or Failed |
| Error | Error details |

## Error Handling

The application handles:

- Invalid input directories.
- Invalid output dimensions.
- Invalid JPEG quality.
- Unsupported or corrupted images.
- Existing output filenames.
- Individual image processing failures.

An individual image failure does not stop the processing of other images.

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest -v tests/test_image_resizer.py
```

## Future Improvements

- Recursive directory scanning.
- Progress bar.
- GUI using PySide6.
- Parallel image processing.
- Additional output formats.
- Image compression statistics.
- Configurable image naming conventions.

## License

This project is available under the MIT License.
