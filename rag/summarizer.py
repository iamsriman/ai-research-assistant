from groq import Groq

from config.settings import settings
from vector_store.manager import get_document_chunks


client = Groq(
    api_key=settings.GROQ_API_KEY
)


MODEL_NAME = "llama-3.3-70b-versatile"

# Number of our document chunks sent in each partial-summary request.
CHUNKS_PER_BATCH = 5


SUMMARY_PROMPTS = {
    "executive": """
Create a concise executive summary.

Focus on:
- Main purpose
- Main problem
- Key findings
- Important conclusions
""",

    "technical": """
Create a technical summary.

Focus on:
- Technical problem
- Methodology
- Models, algorithms, or techniques
- Experiments
- Results
- Limitations
- Technical conclusions
""",

    "bullet": """
Summarize the content using clear bullet points.

Include:
- Main topic
- Important concepts
- Methods
- Results
- Conclusions
""",

    "key_takeaways": """
Extract the most important takeaways.

Focus on:
- Major ideas
- Findings
- Conclusions
- Practical insights
"""
}


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a research document summarization assistant. "
                    "Use only the provided document content. "
                    "Do not add outside information."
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


def create_batches(
    chunks: list,
    batch_size: int = CHUNKS_PER_BATCH
):
    """
    Split document chunks into smaller groups.
    """

    return [
        chunks[index:index + batch_size]
        for index in range(0, len(chunks), batch_size)
    ]


def summarize_batch(
    batch: list,
    summary_type: str,
    batch_number: int
):
    batch_text = "\n\n".join(
        f"""
Page {chunk["metadata"]["page_number"]}:
{chunk["text"]}
"""
        for chunk in batch
    )

    prompt = f"""
You are processing one section of a larger research document.

Create an intermediate summary of this section.

Final summary type requested:
{summary_type}

Pay attention to information useful for the final summary.

DOCUMENT SECTION {batch_number}:

{batch_text}

Do not add outside information.
"""

    return call_llm(prompt)


def summarize_document(
    document_id: str,
    summary_type: str
):
    if summary_type not in SUMMARY_PROMPTS:
        raise ValueError(
            "Invalid summary type. Use executive, technical, "
            "bullet, or key_takeaways."
        )

    chunks = get_document_chunks(document_id)

    if not chunks:
        raise ValueError(
            "No indexed content found for this document."
        )

    document_name = chunks[0]["metadata"]["file_name"]

    # -------------------------
    # MAP STAGE
    # -------------------------

    batches = create_batches(chunks)

    partial_summaries = []

    for batch_number, batch in enumerate(
        batches,
        start=1
    ):
        partial_summary = summarize_batch(
            batch=batch,
            summary_type=summary_type,
            batch_number=batch_number
        )

        partial_summaries.append(
            partial_summary
        )

    # -------------------------
    # REDUCE STAGE
    # -------------------------

    combined_summaries = "\n\n".join(
        f"""
SECTION {index} SUMMARY:

{summary}
"""
        for index, summary in enumerate(
            partial_summaries,
            start=1
        )
    )

    final_prompt = f"""
You are creating the final summary of a research document.

Document:
{document_name}

The document was processed in sections.
Below are summaries of those sections.

FINAL SUMMARY INSTRUCTIONS:

{SUMMARY_PROMPTS[summary_type]}

SECTION SUMMARIES:

{combined_summaries}

Create one coherent final summary.

Important:
- Use only information contained in the section summaries.
- Remove repetition.
- Preserve important findings.
- Do not invent information.
"""

    final_summary = call_llm(
        final_prompt
    )

    pages = sorted({
        chunk["metadata"]["page_number"]
        for chunk in chunks
    })

    return {
        "document_id": document_id,
        "document": document_name,
        "summary_type": summary_type,
        "summary": final_summary,
        "pages_used": pages,
        "chunks_processed": len(chunks),
        "batches_processed": len(batches)
    }