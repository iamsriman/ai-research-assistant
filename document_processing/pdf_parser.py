import fitz  # PyMuPDF


def extract_pdf_pages(file_path: str):
    """
    Extract text from a PDF page by page.

    Returns:
        [
            {
                "page_number": 1,
                "text": "..."
            }
        ]
    """

    pages = []

    with fitz.open(file_path) as pdf:
        for page_index, page in enumerate(pdf):
            text = page.get_text("text")

            pages.append({
                "page_number": page_index + 1,
                "text": text
            })

    return pages