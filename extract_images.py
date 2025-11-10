"""
Module for extracting embedded images from PDF files using PyMuPDF.
"""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)


def extract_images_from_pdf(pdf_path: Path) -> List[Dict[str, Any]]:
    """
    Extract all embedded images from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        List of dictionaries containing image metadata and image data
        Each dict contains: page, image_id, bbox, width, height, image_data
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    images = []
    try:
        doc = fitz.open(pdf_path)
        logger.info(f"Opened PDF: {pdf_path} with {len(doc)} pages")
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            image_list = page.get_images()
            
            logger.info(f"Page {page_num + 1}: Found {len(image_list)} images")
            
            for img_idx, img in enumerate(image_list):
                try:
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    # Get image dimensions
                    width = base_image["width"]
                    height = base_image["height"]
                    
                    # Get image bounding box on the page
                    image_rects = page.get_image_rects(xref)
                    bbox = None
                    if image_rects:
                        rect = image_rects[0]
                        bbox = [rect.x0, rect.y0, rect.x1, rect.y1]
                    else:
                        # Fallback: use page dimensions if bbox not found
                        bbox = [0.0, 0.0, float(width), float(height)]
                    
                    image_data = {
                        "page": page_num + 1,
                        "image_id": img_idx + 1,
                        "bbox": bbox,
                        "width": width,
                        "height": height,
                        "image_data": image_bytes,
                        "image_ext": image_ext,
                        "xref": xref
                    }
                    
                    images.append(image_data)
                    logger.debug(f"Extracted image {img_idx + 1} from page {page_num + 1}: {width}x{height}")
                    
                except Exception as e:
                    logger.warning(f"Failed to extract image {img_idx + 1} from page {page_num + 1}: {e}")
                    continue
        
        doc.close()
        logger.info(f"Total images extracted: {len(images)}")
        
    except Exception as e:
        logger.error(f"Error processing PDF {pdf_path}: {e}")
        raise
    
    return images

