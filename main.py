"""
Main CLI entry point for PDF image text extraction tool.
"""
import os
# Fix OpenMP conflict between OpenCV and EasyOCR
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import argparse
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import fitz  # PyMuPDF

from extract_images import extract_images_from_pdf
from analyze_images import analyze_image
from export_utils import export_results

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def highlight_ocr_text_on_pdf(
    pdf_path: Path,
    image_result: Dict[str, Any],
    image_data: Dict[str, Any],
    output_pdf_path: Path
) -> None:
    """
    Highlight OCR-detected text on the PDF page.
    
    Args:
        pdf_path: Original PDF path
        image_result: Analysis result with text_boxes
        image_data: Original image data with page_obj and bbox
        output_pdf_path: Path to save highlighted PDF
    """
    try:
        doc = fitz.open(pdf_path)
        page_num = image_result["page"] - 1
        page = doc[page_num]
        
        # Get image bbox on page
        img_bbox = image_data["bbox"]
        img_x0, img_y0, img_x1, img_y1 = img_bbox
        
        # Get image dimensions
        img_width = image_data["width"]
        img_height = image_data["height"]
        
        # Calculate scale factors
        scale_x = (img_x1 - img_x0) / img_width
        scale_y = (img_y1 - img_y0) / img_height 
        
        # Draw highlights for each text box
        text_boxes = image_result.get("text_boxes", [])
        for text_box in text_boxes:
            # OCR bbox is relative to image, convert to page coordinates
            ocr_x0, ocr_y0, ocr_x1, ocr_y1 = text_box["bbox"]
            
            # Map OCR coordinates to page coordinates
            page_x0 = img_x0 + (ocr_x0 * scale_x)
            page_y0 = img_y0 + (ocr_y0 * scale_y)
            page_x1 = img_x0 + (ocr_x1 * scale_x)
            page_y1 = img_y0 + (ocr_y1 * scale_y)
            
            # Create highlight rectangle
            rect = fitz.Rect(page_x0, page_y0, page_x1, page_y1)
            
            # Add highlight annotation
            highlight = page.add_highlight_annot(rect)
            highlight.set_colors(stroke=[1, 1, 0])  # Yellow highlight
            highlight.update()
        
        output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output_pdf_path)
        doc.close()
        
        logger.info(f"Highlighted PDF saved to: {output_pdf_path}")
        
    except Exception as e:
        logger.error(f"Error highlighting PDF: {e}")
        raise


def process_pdf(input_path: Path, output_path: Path, highlight: bool = True) -> None:
    """
    Main pipeline to process PDF: extract images, analyze, and export.
    
    Args:
        input_path: Path to input PDF
        output_path: Path to output results file
        highlight: Whether to create highlighted PDF for first image with text
    """
    logger.info(f"Starting PDF processing: {input_path}")
    
    # Step 1: Extract images
    logger.info("Step 1: Extracting images from PDF...")
    images = extract_images_from_pdf(input_path)
    
    if not images:
        logger.warning("No images found in PDF")
        return
    
    # Step 2: Analyze images for text
    logger.info("Step 2: Analyzing images for text content...")
    results = []
    first_text_image_data = None
    first_text_result = None
    
    for image_data in images:
        result = analyze_image(image_data)
        results.append(result)
        
        # Track first image with text for highlighting
        if result["has_text"] and first_text_image_data is None:
            first_text_image_data = image_data
            first_text_result = result
    
    # Step 3: Export results
    logger.info(f"Step 3: Exporting results to {output_path}...")
    export_results(results, output_path)
    
    # Step 4: Highlight first image with text
    if highlight and first_text_result and first_text_image_data:
        logger.info("Step 4: Creating highlighted PDF...")
        highlight_path = output_path.parent / f"{output_path.stem}_highlighted.pdf"
        
        # Re-extract to get fresh page objects (since doc was closed)
        # Actually, we need to reopen the PDF for highlighting
        highlight_ocr_text_on_pdf(
            input_path,
            first_text_result,
            first_text_image_data,
            highlight_path
        )
    
    logger.info("Processing complete!")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Extract and analyze text from images in PDF files"
    )
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Path to input PDF file"
    )
    parser.add_argument(
        "--out",
        type=str,
        required=True,
        help="Path to output file (JSON or CSV)"
    )
    parser.add_argument(
        "--no-highlight",
        action="store_true",
        help="Disable PDF highlighting"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Set logging level"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    
    # Validate paths
    input_path = Path(args.input)
    output_path = Path(args.out)
    
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        return 1
    
    try:
        process_pdf(input_path, output_path, highlight=not args.no_highlight)
        return 0
    except Exception as e:
        logger.error(f"Processing failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())

