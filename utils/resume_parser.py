import os
import PyPDF2
import pdfplumber
import docx

def extract_text_from_pdf(filepath):
    """
    Extracts text from a PDF file using pdfplumber for better formatting retention.
    Falls back to PyPDF2 if pdfplumber fails.
    """
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"pdfplumber failed: {e}. Falling back to PyPDF2.")
        try:
            with open(filepath, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e2:
            print(f"PyPDF2 also failed: {e2}")
            return None
            
    return text.strip()

def extract_text_from_docx(filepath):
    """
    Extracts text from a DOCX file using python-docx.
    """
    try:
        doc = docx.Document(filepath)
        text = [paragraph.text for paragraph in doc.paragraphs]
        return '\n'.join(text)
    except Exception as e:
        print(f"Error reading docx: {e}")
        return None

def extract_text(filepath):
    """
    Wrapper function to handle both PDF and DOCX based on file extension.
    """
    _, ext = os.path.splitext(filepath)
    ext = ext.lower()
    
    if ext == '.pdf':
        return extract_text_from_pdf(filepath)
    elif ext in ['.docx', '.doc']: # Note: python-docx only supports .docx, .doc might need other tools, but we'll try
        return extract_text_from_docx(filepath)
    else:
        print(f"Unsupported file format: {ext}")
        return None
