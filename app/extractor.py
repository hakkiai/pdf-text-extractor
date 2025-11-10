# app/extractor.py

import os
import io
from typing import Dict, Any, List

import pdfplumber
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
import cv2
import numpy as np

from app.utils import *

# Optional: If tesseract is not in your PATH, include the following line
# pytesseract.pytesseract.tesseract_cmd = r'<full_path_to_your_tesseract_executable>'
# Example for Windows:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def extract_native_text(pdf_path: str) -> Dict[str, Any]:
    """
    Extracts native text content and metadata from a PDF.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        A dictionary containing extracted text and metadata.
    """
    text_content = []
    metadata = {}
    try:
        with pdfplumber.open(pdf_path) as pdf:
            metadata['page_count'] = len(pdf.pages)
            metadata['properties'] = pdf.metadata
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    text_content.append({
                        'page': i + 1,
                        'text': text
                    })
    except Exception as e:
        print(f"Error extracting native text: {e}")
        return {"error": str(e)}

    return {
        "metadata": metadata,
        "native_text": text_content
    }


def ocr_image(image: Image.Image) -> str:
    """
    Performs OCR on a single image.

    Args:
        image: A PIL Image object.

    Returns:
        The extracted text as a string.
    """
    try:
        # Optional: Image preprocessing can be done here using OpenCV
        # Convert PIL image to OpenCV format
        open_cv_image = np.array(image)
        # Convert RGB to BGR
        open_cv_image = open_cv_image[:, :, ::-1].copy()
        # Convert to grayscale
        gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        text = pytesseract.image_to_string(thresh)
        return text
    except Exception as e:
        print(f"Error during OCR: {e}")
        return ""


def process_pdf(pdf_path: str) -> Dict[str, Any]:
    """
    Processes a PDF to extract both native text and text from images using OCR.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        A dictionary with the combined extracted text and metadata.
    """
    if not os.path.exists(pdf_path):
        return {"error": "File not found."}

    # 1. Extract native text
    extraction_result = extract_native_text(pdf_path)
    if "error" in extraction_result:
        return extraction_result

    # 2. Extract images and perform OCR
    ocr_content = []
    try:
        images = convert_from_path(pdf_path)
        for i, image in enumerate(images):
            # Check if the page has any significant content before OCR
            # This is a simple check, more sophisticated methods can be used
            if np.mean(np.array(image)) < 250: # Heuristic to avoid blank pages
                text = ocr_image(image)
                if text and text.strip():
                    ocr_content.append({
                        'page': i + 1,
                        'text': text.strip()
                    })
    except Exception as e:
        print(f"Error extracting images or performing OCR: {e}")
        extraction_result["ocr_error"] = str(e)


    extraction_result['ocr_text'] = ocr_content

    return extraction_result

def format_output(result: Dict[str, Any], output_format: str) -> str:
    """
    Formats the extraction result into the specified format.

    Args:
        result: The dictionary returned by process_pdf.
        output_format: The desired output format ('txt', 'json', 'md').

    Returns:
        The formatted string.
    """
    if output_format == 'json':
        import json
        return json.dumps(result, indent=4)
    
    output_str = ""
    if output_format == 'md':
        output_str += f"# Extraction Results\n\n"
        if 'metadata' in result:
            output_str += f"## Metadata\n"
            output_str += f"- Page Count: {result['metadata'].get('page_count')}\n\n"

    if 'native_text' in result and result['native_text']:
        output_str += "## Native Text\n\n" if output_format == 'md' else "--- Native Text ---\\n\n"
        for item in result['native_text']:
            output_str += f"### Page {item['page']}\n\n" if output_format == 'md' else f"--- Page {item['page']} ---\\n\n"
            output_str += f"{item['text']}\n\n"

    if 'ocr_text' in result and result['ocr_text']:
        output_str += "## OCR Text from Images\n\n" if output_format == 'md' else "--- OCR Text from Images ---\\n\n"
        for item in result['ocr_text']:
            output_str += f"### Page {item['page']}\n\n" if output_format == 'md' else f"--- Page {item['page']} ---\\n\n"
            output_str += f"{item['text']}\n\n"
            
    return output_str
