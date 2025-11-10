"""
Module for exporting analysis results to CSV and JSON formats.
"""
import logging
import json
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd

logger = logging.getLogger(__name__)


def export_to_json(results: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Export results to JSON format.
    
    Args:
        results: List of result dictionaries
        output_path: Path to output JSON file
    """
    try:
        # Prepare clean results (remove internal fields)
        clean_results = []
        for result in results:
            clean_result = {
                "page": result["page"],
                "image_id": result["image_id"],
                "bbox": result["bbox"],
                "width": result["width"],
                "height": result["height"],
                "has_text": result["has_text"],
                "text_snippet": result["text_snippet"]
            }
            clean_results.append(clean_result)
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(clean_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(clean_results)} results to JSON: {output_path}")
        
    except Exception as e:
        logger.error(f"Error exporting to JSON: {e}")
        raise


def export_to_csv(results: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Export results to CSV format.
    
    Args:
        results: List of result dictionaries
        output_path: Path to output CSV file
    """
    try:
        # Prepare clean results
        clean_results = []
        for result in results:
            clean_result = {
                "page": result["page"],
                "image_id": result["image_id"],
                "bbox": str(result["bbox"]),  # Convert list to string for CSV
                "width": result["width"],
                "height": result["height"],
                "has_text": result["has_text"],
                "text_snippet": result["text_snippet"]
            }
            clean_results.append(clean_result)
        
        df = pd.DataFrame(clean_results)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False, encoding='utf-8')
        
        logger.info(f"Exported {len(clean_results)} results to CSV: {output_path}")
        
    except Exception as e:
        logger.error(f"Error exporting to CSV: {e}")
        raise


def export_results(results: List[Dict[str, Any]], output_path: Path) -> None:
    """
    Export results based on file extension (JSON or CSV).
    
    Args:
        results: List of result dictionaries
        output_path: Path to output file (determines format)
    """
    suffix = output_path.suffix.lower()
    
    if suffix == '.json':
        export_to_json(results, output_path)
    elif suffix == '.csv':
        export_to_csv(results, output_path)
    else:
        raise ValueError(f"Unsupported output format: {suffix}. Use .json or .csv")

