"""
Module for analyzing images to detect and extract text using OpenCV and EasyOCR.
"""
import os
# Fix OpenMP conflict between OpenCV and EasyOCR
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import logging
from typing import Dict, Any, List, Tuple, Optional
import cv2
import numpy as np
import easyocr
from PIL import Image
import io

logger = logging.getLogger(__name__)

# Initialize EasyOCR reader (lazy initialization)
_reader: Optional[easyocr.Reader] = None


def get_ocr_reader() -> easyocr.Reader:
    """
    Get or create EasyOCR reader instance (singleton pattern).
    
    Returns:
        EasyOCR Reader instance
    """
    global _reader
    if _reader is None:
        logger.info("Initializing EasyOCR reader...")
        _reader = easyocr.Reader(['en'], gpu=False)
        logger.info("EasyOCR reader initialized")
    return _reader


def image_bytes_to_cv2(image_bytes: bytes) -> np.ndarray:
    """
    Convert image bytes to OpenCV format (numpy array).
    
    Args:
        image_bytes: Raw image bytes
        
    Returns:
        OpenCV image as numpy array (BGR format)
    """
    try:
        pil_image = Image.open(io.BytesIO(image_bytes))
        cv2_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        return cv2_image
    except Exception as e:
        logger.error(f"Error converting image bytes to CV2: {e}")
        raise


def preprocess_image_for_ocr(cv2_image: np.ndarray) -> np.ndarray:
    """
    Preprocess image to improve OCR accuracy.
    
    Args:
        cv2_image: OpenCV image (BGR format)
        
    Returns:
        Preprocessed image (grayscale, denoised, thresholded)
    """
    # Convert to grayscale
    if len(cv2_image.shape) == 3:
        gray = cv2.cvtColor(cv2_image, cv2.COLOR_BGR2GRAY)
    else:
        gray = cv2_image
    
    # Apply denoising
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    
    # Apply thresholding
    _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return thresh


def detect_text_in_image(image_bytes: bytes) -> Tuple[bool, str, List[Dict[str, Any]]]:
    """
    Detect and extract text from an image using EasyOCR.
    
    Args:
        image_bytes: Raw image bytes
        
    Returns:
        Tuple of (has_text: bool, text_snippet: str, text_boxes: List[Dict])
        text_boxes contains OCR bounding boxes for highlighting
    """
    try:
        cv2_image = image_bytes_to_cv2(image_bytes)
        
        # EasyOCR works well with the original image, but we can use preprocessed if needed
        # For better accuracy, we'll use the preprocessed version
        preprocessed = preprocess_image_for_ocr(cv2_image)
        
        # Get EasyOCR reader
        reader = get_ocr_reader()
        
        # Run OCR - EasyOCR returns list of (bbox_coords, text, confidence)
        # bbox_coords is list of 4 points: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        ocr_results = reader.readtext(preprocessed)
        
        # Extract text and bounding boxes
        text_parts = []
        text_boxes = []
        
        for bbox_coords, text, confidence in ocr_results:
            # Filter out low confidence and empty text
            if text and text.strip() and confidence > 0.1:
                # Convert EasyOCR bbox format to [x0, y0, x1, y1]
                # EasyOCR bbox is list of 4 corner points
                x_coords = [point[0] for point in bbox_coords]
                y_coords = [point[1] for point in bbox_coords]
                
                x0 = int(min(x_coords))
                y0 = int(min(y_coords))
                x1 = int(max(x_coords))
                y1 = int(max(y_coords))
                
                text_clean = text.strip()
                text_parts.append(text_clean)
                text_boxes.append({
                    'text': text_clean,
                    'bbox': [x0, y0, x1, y1],
                    'confidence': float(confidence)
                })
        
        full_text = ' '.join(text_parts)
        has_text = len(text_parts) > 0
        
        if has_text:
            logger.debug(f"Detected text: {full_text[:50]}... ({len(text_parts)} words)")
        
        return has_text, full_text, text_boxes
        
    except Exception as e:
        logger.warning(f"Error during OCR: {e}")
        return False, "", []


def analyze_image(image_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze a single image for text content.
    
    Args:
        image_data: Dictionary containing image metadata and bytes
        
    Returns:
        Updated dictionary with has_text and text_snippet fields
    """
    image_bytes = image_data["image_data"]
    
    has_text, text_snippet, text_boxes = detect_text_in_image(image_bytes)
    
    result = {
        "page": image_data["page"],
        "image_id": image_data["image_id"],
        "bbox": image_data["bbox"],
        "width": image_data["width"],
        "height": image_data["height"],
        "has_text": has_text,
        "text_snippet": text_snippet,
        "text_boxes": text_boxes  # For highlighting
    }
    
    return result

