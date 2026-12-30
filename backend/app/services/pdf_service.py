import pymupdf as fitz


def extract_text(pdf_path: str):
    """
    Extract text from all pages of a PDF, preserving page boundaries cleanly.

    Returns:
        tuple:
            text (str)
            total_pages (int)
    """
    document = fitz.open(pdf_path)
    pages = document.page_count

    page_texts = []
    for page in document:
        page_text = (page.get_text() or "").strip()
        if page_text:
            page_texts.append(page_text)

    document.close()
    return "\n\n".join(page_texts), pages
