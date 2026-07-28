from groq import Groq

from config.settings import settings
from vector_store.manager import get_document_chunks


client = Groq(
    api_key=settings.GROQ_API_KEY
)

MODEL_NAME = "llama-3.3-70b-versatile"

# Keep comparison input intentionally small
MAX_CHARS_PER_DOCUMENT = 12000


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a research document comparison assistant. "
                    "Use only the supplied document information. "
                    "Do not use outside knowledge or invent facts."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    return response.choices[0].message.content


def prepare_document_for_comparison(
    document_id: str
):
    chunks = get_document_chunks(document_id)

    if not chunks:
        raise ValueError(
            f"No indexed content found for document {document_id}."
        )

    document_name = chunks[0]["metadata"]["file_name"]

    text_parts = []

    current_length = 0

    for chunk in chunks:

        text = (
            f'\nPage {chunk["metadata"]["page_number"]}:\n'
            f'{chunk["text"]}\n'
        )

        if current_length + len(text) > MAX_CHARS_PER_DOCUMENT:
            break

        text_parts.append(text)
        current_length += len(text)

    return {
        "document_id": document_id,
        "document": document_name,
        "content": "\n".join(text_parts)
    }


def compare_documents(
    document_ids: list[str]
):
    unique_ids = list(dict.fromkeys(document_ids))

    if len(unique_ids) < 2:
        raise ValueError(
            "At least two different documents are required."
        )

    documents = [
        prepare_document_for_comparison(document_id)
        for document_id in unique_ids
    ]

    document_text = "\n\n".join(
        f"""
==============================
DOCUMENT {index}
==============================

Document Name:
{document["document"]}

Content:

{document["content"]}
"""
        for index, document in enumerate(
            documents,
            start=1
        )
    )

    prompt = f"""
Compare the following documents.

Create a structured comparison covering:

1. Overview of Each Document
2. Main Objective
3. Similarities
4. Key Differences
5. Methodologies
6. Models / Techniques
7. Implementation Approaches
8. Experiments and Results
9. Advantages
10. Limitations / Disadvantages
11. Conclusions

Important rules:

- Use ONLY the provided content.
- Clearly mention which document each point belongs to.
- Do not invent missing information.
- If something cannot be compared, explicitly say so.
- Keep the comparison concise.

DOCUMENTS:

{document_text}
"""

    comparison = call_llm(prompt)

    return {
        "documents": [
            {
                "document_id": document["document_id"],
                "document": document["document"]
            }
            for document in documents
        ],
        "comparison": comparison
    }