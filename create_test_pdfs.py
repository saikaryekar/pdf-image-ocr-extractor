"""
Script to create test PDFs with embedded images for testing the OCR tool.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import fitz  # PyMuPDF
import io


def create_test_pdf_with_text_image(output_path: Path):
    """Create a test PDF with an image containing text."""
    # Create an image with text
    img_width, img_height = 800, 600
    img = Image.new('RGB', (img_width, img_height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a font, fallback to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    # Draw text on image
    text_lines = [
        "Fire Door - Width 1200mm",
        "Height: 2100mm",
        "Material: Steel",
        "Rating: 2 Hours"
    ]
    
    y_offset = 100
    for line in text_lines:
        draw.text((50, y_offset), line, fill='black', font=font)
        y_offset += 80
    
    # Convert PIL image to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # Create PDF and add image
    doc = fitz.open()
    page = doc.new_page(width=img_width, height=img_height)
    
    # Insert image
    img_rect = fitz.Rect(0, 0, img_width, img_height)
    page.insert_image(img_rect, stream=img_bytes.getvalue())
    
    doc.save(output_path)
    doc.close()
    print(f"Created test PDF with text image: {output_path}")


def create_test_pdf_with_logo_image(output_path: Path):
    """Create a test PDF with an image without text (logo)."""
    # Create a simple logo-like image
    img_width, img_height = 400, 400
    img = Image.new('RGB', (img_width, img_height), color='lightblue')
    draw = ImageDraw.Draw(img)
    
    # Draw a simple geometric shape (no text)
    draw.ellipse([50, 50, 350, 350], fill='darkblue', outline='black', width=5)
    draw.rectangle([150, 150, 250, 250], fill='white', outline='black', width=3)
    
    # Convert PIL image to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # Create PDF and add image
    doc = fitz.open()
    page = doc.new_page(width=800, height=600)
    
    # Insert image at specific position
    img_rect = fitz.Rect(200, 100, 600, 500)
    page.insert_image(img_rect, stream=img_bytes.getvalue())
    
    # Add some PDF text (not in image)
    text_rect = fitz.Rect(50, 50, 750, 80)
    page.insert_text(text_rect.tl, "Construction Project Specification", fontsize=20)
    
    doc.save(output_path)
    doc.close()
    print(f"Created test PDF with logo image: {output_path}")


def create_test_pdf_mixed(output_path: Path):
    """Create a test PDF with multiple images (some with text, some without)."""
    doc = fitz.open()
    
    # Page 1: Image with text
    img1 = Image.new('RGB', (600, 400), color='white')
    draw1 = ImageDraw.Draw(img1)
    try:
        font = ImageFont.truetype("arial.ttf", 30)
    except:
        font = ImageFont.load_default()
    draw1.text((50, 150), "BID ITEM #12345", fill='black', font=font)
    draw1.text((50, 200), "Concrete Foundation", fill='black', font=font)
    
    img1_bytes = io.BytesIO()
    img1.save(img1_bytes, format='PNG')
    img1_bytes.seek(0)
    
    page1 = doc.new_page(width=800, height=600)
    img1_rect = fitz.Rect(100, 100, 700, 500)
    page1.insert_image(img1_rect, stream=img1_bytes.getvalue())
    
    # Page 2: Logo image (no text)
    img2 = Image.new('RGB', (300, 300), color='lightgray')
    draw2 = ImageDraw.Draw(img2)
    draw2.ellipse([50, 50, 250, 250], fill='red', outline='black', width=5)
    
    img2_bytes = io.BytesIO()
    img2.save(img2_bytes, format='PNG')
    img2_bytes.seek(0)
    
    page2 = doc.new_page(width=800, height=600)
    img2_rect = fitz.Rect(250, 150, 550, 450)
    page2.insert_image(img2_rect, stream=img2_bytes.getvalue())
    
    doc.save(output_path)
    doc.close()
    print(f"Created mixed test PDF: {output_path}")


if __name__ == "__main__":
    # Create test PDFs directory
    test_dir = Path("tests/sample_pdfs")
    test_dir.mkdir(parents=True, exist_ok=True)
    
    # Create test PDFs
    create_test_pdf_with_text_image(test_dir / "test_with_text.pdf")
    create_test_pdf_with_logo_image(test_dir / "test_logo_only.pdf")
    create_test_pdf_mixed(test_dir / "test_mixed.pdf")
    
    print("\nTest PDFs created successfully!")

