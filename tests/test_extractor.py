# tests/test_extractor.py

import unittest
from unittest.mock import patch, MagicMock
import os
import pdfplumber
from PIL import Image
import numpy as np

# Add the project root to the Python path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.extractor import extract_native_text, ocr_image, process_pdf

class TestExtractor(unittest.TestCase):

    def setUp(self):
        """Set up test environment."""
        self.samples_dir = os.path.join(os.path.dirname(__file__), 'sample_pdfs')
        os.makedirs(self.samples_dir, exist_ok=True)
        
        # --- Test Files ---
        # You should create these files in the tests/sample_pdfs/ directory
        # to run the tests successfully.
        
        # 1. A simple text-based PDF
        self.text_pdf_path = os.path.join(self.samples_dir, 'text_only.pdf')
        # 2. A PDF containing only an image with text
        self.image_pdf_path = os.path.join(self.samples_dir, 'image_only.pdf')
        # 3. A test image file
        self.test_image_path = os.path.join(self.samples_dir, 'test_image.png')

        # Create placeholder files if they don't exist
        if not os.path.exists(self.text_pdf_path):
            # This is a placeholder. For a real test, you need a valid PDF file.
            # For now, we'll mock the behavior.
            pass

        if not os.path.exists(self.test_image_path):
            # Create a dummy image for testing the OCR function
            try:
                Image.new('RGB', (100, 50), color = 'white').save(self.test_image_path)
            except Exception as e:
                print(f"Could not create dummy image: {e}")


    @patch('pdfplumber.open')
    def test_extract_native_text(self, mock_pdfplumber_open):
        """Test extracting native text from a PDF."""
        # Mocking the pdfplumber library
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "This is a test."
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page]
        mock_pdf.metadata = {"Title": "Test PDF"}
        mock_context_manager = MagicMock()
        mock_context_manager.__enter__.return_value = mock_pdf
        mock_pdfplumber_open.return_value = mock_context_manager

        result = extract_native_text(self.text_pdf_path)

        self.assertIn('native_text', result)
        self.assertEqual(len(result['native_text']), 1)
        self.assertEqual(result['native_text'][0]['text'], "This is a test.")
        self.assertIn('metadata', result)
        self.assertEqual(result['metadata']['properties']['Title'], "Test PDF")

    @patch('pytesseract.image_to_string')
    def test_ocr_image(self, mock_image_to_string):
        """Test the OCR image function."""
        mock_image_to_string.return_value = "OCR test text"
        
        # Use the dummy image created in setUp
        if os.path.exists(self.test_image_path):
            image = Image.open(self.test_image_path)
            text = ocr_image(image)
            self.assertEqual(text, "OCR test text")

    @patch('app.extractor.extract_native_text')
    @patch('app.extractor.convert_from_path')
    @patch('app.extractor.ocr_image')
    def test_process_pdf_mixed_content(self, mock_ocr_image, mock_convert_from_path, mock_extract_native_text):
        """Test processing a PDF with both native text and images."""
        # Mock the return values of the functions
        mock_extract_native_text.return_value = {
            "metadata": {"page_count": 1},
            "native_text": [{"page": 1, "text": "Native text."}]
        }
        
        # Create a dummy image for the mock
        dummy_image = Image.new('RGB', (600, 800), color='white')
        mock_convert_from_path.return_value = [dummy_image]
        
        mock_ocr_image.return_value = "Text from image."

        # Process a dummy PDF path
        result = process_pdf("dummy_path.pdf")

        # Asserts
        self.assertIn("native_text", result)
        self.assertEqual(result["native_text"][0]["text"], "Native text.")
        
        self.assertIn("ocr_text", result)
        self.assertTrue(any(item['text'] == 'Text from image.' for item in result['ocr_text']))
        
        # Verify that the mocks were called
        mock_extract_native_text.assert_called_once()
        mock_convert_from_path.assert_called_once()
        mock_ocr_image.assert_called()


if __name__ == '__main__':
    unittest.main()
