# PDF Image OCR Extractor

A modular Python tool for extracting embedded images from PDF files and analyzing them for text content using OCR. Designed for analyzing construction/bidding PDFs.

## Features

- Extract all embedded images from PDF files
- Detect and extract text from images using OCR (EasyOCR + OpenCV)
- Export structured results to JSON or CSV
- Highlight OCR-detected text on the first image containing text
- Modular, production-style codebase with type hints and logging

## Requirements

- Python 3.11+

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

Note: EasyOCR will automatically download required model files on first use. This may take a few minutes.

## Usage

### Basic Usage

```bash
python main.py --input path/to/your.pdf --out results.json
```

### Export to CSV

```bash
python main.py --input path/to/your.pdf --out results.csv
```

### Disable PDF Highlighting

```bash
python main.py --input path/to/your.pdf --out results.json --no-highlight
```

### Set Logging Level

```bash
python main.py --input path/to/your.pdf --out results.json --log-level DEBUG
```

## Output Format

The tool exports results in JSON or CSV format with the following structure:

```json
[
  {
    "page": 1,
    "image_id": 2,
    "bbox": [120.0, 200.0, 400.0, 450.0],
    "width": 640,
    "height": 480,
    "has_text": true,
    "text_snippet": "Fire Door - Width 1200mm"
  }
]
```

## Project Structure

```
Image_OCR_Extractor/
├── extract_images.py      # PDF image extraction module
├── analyze_images.py      # OCR text detection module
├── export_utils.py        # CSV/JSON export module
├── main.py                # CLI entry point and orchestration
├── create_test_pdfs.py    # Script to generate test PDFs
├── requirements.txt       # Python dependencies
├── tests/
│   └── sample_pdfs/       # Test PDF files
├── results/               # Output directory (created automatically)
└── README.md
```

## Testing

1. Generate test PDFs:
```bash
python create_test_pdfs.py
```

2. Run the tool on a test PDF:
```bash
python main.py --input tests/sample_pdfs/test_with_text.pdf --out results/test_output.json
```

## Module Descriptions

### extract_images.py
Handles PDF parsing and image extraction using PyMuPDF (fitz). Extracts image metadata including page number, bounding box, dimensions, and raw image bytes.

### analyze_images.py
Performs OCR analysis on extracted images using OpenCV for preprocessing and pytesseract for text detection. Returns text snippets and bounding boxes for detected text.

### export_utils.py
Handles exporting analysis results to JSON or CSV formats with proper formatting and error handling.

### main.py
Orchestrates the entire pipeline: extraction → analysis → export → highlighting. Provides CLI interface with argparse.


## Dependencies

- PyMuPDF (fitz) - PDF parsing and image extraction
- OpenCV (cv2) - Image preprocessing
- EasyOCR - OCR text detection
- pandas - Data handling for CSV export
- Pillow (PIL) - Image processing
- pathlib - Path operations (standard library)
- argparse - CLI parsing (standard library)
- logging - Logging (standard library)

