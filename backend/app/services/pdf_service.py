import pymupdf as fitz
def extract_text(pdf_path: str):
    """
    Extract all text from a PDF.

    Returns:
        tuple:
            text (str)
            total_pages (int)
    """

    document = fitz.open(pdf_path)

    pages = document.page_count

    text = ""

    for page in document:

        text += page.get_text()

    document.close()

    return text, pages
