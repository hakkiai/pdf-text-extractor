# PDF Text Extractor 📄➡️📝

A simple but powerful Python tool to extract text from your PDF files. It handles both standard text and text within images (like scans) using OCR technology.

## What it does
- **Reads PDF files:** Give it a PDF, and it gets to work.
- **Extracts Standard Text:** Pulls out all the regular, selectable text.
- **Reads Text from Images (OCR):** Finds images in the PDF and uses Tesseract OCR to read the text in them.
- **Two Ways to Use:** Comes with a simple command-line tool and an easy-to-use web interface.

## 1. Prerequisites
Before you start, you need to install a couple of things:

- **Python:** Make sure you have Python 3.6 or newer.
- **Tesseract:** This is for the OCR (reading text from images).
  - **Windows:** [Download and install from here](https://github.com/UB-Mannheim/tesseract/wiki). **Important:** Add it to your system PATH during installation.
  - **macOS:** `brew install tesseract`
  - **Linux:** `sudo apt-get install tesseract-ocr`
- **Poppler:** This helps the tool process PDF images.
  - **Windows:** [Download the latest version](https://github.com/oschwartz10612/poppler-windows/releases/), unzip it, and add the `bin` folder to your system PATH.
  - **macOS:** `brew install poppler`
  - **Linux:** `sudo apt-get install poppler-utils`

## 2. Installation
Open your terminal, navigate to the project folder, and run:
```bash
pip install -r requirements.txt
```

## 3. How to Use
You have two options: the command-line interface or the web app.

### Option A: Command-Line (for quick extractions)
Run the script from your terminal, telling it which PDF to process.

**To display text in the terminal:**
```bash
python main.py "path/to/your/file.pdf"
```
*Example:*
```bash
python main.py "tests/sample_pdfs/Spring Boot Questions Interview.pdf"
```

**To save text to a file:**
```bash
python main.py "path/to/your/file.pdf" --output "my_text.txt"
```

### Option B: Web App (for a user-friendly experience)
This will launch a simple web page where you can upload your PDF.

1.  Run this command in your terminal:
    ```bash
    streamlit run main.py
    ```
2.  Your web browser will open with the application, ready for you to upload a file.

---
That's it! You're ready to start extracting.