# main.py

import argparse
import streamlit as st
import os

from app.extractor import process_pdf, format_output

def run_cli():
    """Runs the command-line interface."""
    parser = argparse.ArgumentParser(description="Extract text from a PDF document.")
    parser.add_argument("pdf_path", help="The path to the PDF file to process.")
    parser.add_argument("--output", help="(Optional) The path to the output file.")
    parser.add_argument("--format", choices=['txt', 'json', 'md'], default='txt', help="(Optional) The output format.")
    
    # Add a flag to indicate if we are running in streamlit mode
    parser.add_argument('--streamlit', action='store_true', help=argparse.SUPPRESS)


    args = parser.parse_args()
    
    if args.streamlit:
        run_streamlit()
        return

    pdf_path = args.pdf_path
    if not os.path.exists(pdf_path):
        print(f"Error: File not found at {pdf_path}")
        return

    # Process the PDF
    extraction_result = process_pdf(pdf_path)

    if "error" in extraction_result:
        print(f"An error occurred: {extraction_result['error']}")
        return

    # Format and save/print the output
    formatted_output = format_output(extraction_result, args.format)

    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(formatted_output)
            print(f"Successfully extracted text to {args.output}")
        except IOError as e:
            print(f"Error writing to output file: {e}")
    else:
        print(formatted_output)

def run_streamlit():
    """Runs the Streamlit web interface."""
    st.title("PDF Text Extractor")

    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

    if uploaded_file is not None:
        # Save the uploaded file to a temporary location
        temp_dir = "temp"
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        
        temp_pdf_path = os.path.join(temp_dir, uploaded_file.name)
        with open(temp_pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.write("Processing PDF...")

        # Process the PDF
        with st.spinner('Extracting text...'):
            extraction_result = process_pdf(temp_pdf_path)

        if "error" in extraction_result:
            st.error(f"An error occurred: {extraction_result['error']}")
        else:
            st.success("Extraction complete!")

            # Display results
            if extraction_result.get('native_text'):
                st.header("Native Text")
                for item in extraction_result['native_text']:
                    st.subheader(f"Page {item['page']}")
                    st.text(item['text'])
            
            if extraction_result.get('ocr_text'):
                st.header("OCR Text from Images")
                for item in extraction_result['ocr_text']:
                    st.subheader(f"Page {item['page']}")
                    st.text(item['text'])

            # Provide download options
            st.header("Download Results")
            for fmt in ['txt', 'json', 'md']:
                formatted_output = format_output(extraction_result, fmt)
                st.download_button(
                    label=f"Download as .{fmt}",
                    data=formatted_output,
                    file_name=f"extracted_text.{fmt}",
                    mime=f"text/{fmt}",
                )
        
        # Clean up the temporary file
        os.remove(temp_pdf_path)


if __name__ == "__main__":
    # A simple check to see if the script is being run by streamlit
    try:
        import sys
        from streamlit.web import cli as stcli
        if any('streamlit' in arg for arg in sys.argv):
             run_streamlit()
        else:
            run_cli()
    except ImportError:
        run_cli()
    except Exception as e:
        # Fallback for other potential streamlit run methods
        if 'streamlit' in str(e):
            run_streamlit()
        else:
            run_cli()
