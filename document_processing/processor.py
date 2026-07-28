from document_processing.pdf_parser import extract_pdf_pages
from document_processing.cleaner import clean_text
from document_processing.chunker import chunk_pages


def process_pdf(file_path: str):
    pages = extract_pdf_pages(file_path)

    cleaned_pages = []

    for page in pages:
        cleaned_text = clean_text(page["text"])

        cleaned_pages.append({
            "page_number": page["page_number"],
            "text": cleaned_text
        })

    chunks = chunk_pages(cleaned_pages)

    return {
        "total_pages": len(pages),
        "total_chunks": len(chunks),
        "chunks": chunks
    }