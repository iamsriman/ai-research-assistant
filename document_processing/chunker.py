def chunk_pages(
    pages,
    chunk_size: int = 300,
    chunk_overlap: int = 50
):
    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size"
        )

    chunks = []

    chunk_id = 0

    step = chunk_size - chunk_overlap

    for page in pages:
        words = page["text"].split()

        for start in range(0, len(words), step):
            chunk_words = words[start:start + chunk_size]

            if not chunk_words:
                continue

            chunk_text = " ".join(chunk_words)

            chunks.append({
                "chunk_id": chunk_id,
                "page_number": page["page_number"],
                "text": chunk_text
            })

            chunk_id += 1

            # Stop if this chunk reached the end
            if start + chunk_size >= len(words):
                break

    return chunks