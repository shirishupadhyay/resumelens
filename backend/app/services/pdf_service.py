import fitz


def extract_text(pdf_path: str):

    document = fitz.open(pdf_path)

    full_text = ""

    for page in document:
        full_text += page.get_text()

    total_pages = len(document)

    document.close()

    return full_text, total_pages
