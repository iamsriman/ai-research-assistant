from groq import Groq

from config.settings import settings
from rag.prompts import RAG_SYSTEM_PROMPT
from rag.query_rewriter import rewrite_query
from vector_store.manager import (
    semantic_search,
    balanced_semantic_search
)


client = Groq(
    api_key=settings.GROQ_API_KEY
)


def build_context(search_results: list) -> str:
    context_parts = []

    for result in search_results:
        metadata = result["metadata"]

        context_parts.append(
            f"""
Document: {metadata["file_name"]}
Page: {metadata["page_number"]}

Content:
{result["text"]}
"""
        )

    return "\n---\n".join(context_parts)


def build_sources(search_results: list) -> list:
    sources = []
    seen = set()

    for result in search_results:
        metadata = result["metadata"]

        source_key = (
            metadata["document_id"],
            metadata["page_number"]
        )

        if source_key in seen:
            continue

        seen.add(source_key)

        sources.append({
            "document_id": metadata["document_id"],
            "document": metadata["file_name"],
            "page_number": metadata["page_number"]
        })

    return sources


def answer_question(
    question: str,
    top_k: int = 5,
    document_ids: list | None = None,
    conversation_history: str = ""
):
    # 1. Rewrite follow-up question into a standalone retrieval query
    retrieval_query = rewrite_query(
        question=question,
        conversation_history=conversation_history
    )

    # 2. Retrieve relevant chunks
    if document_ids and len(document_ids) > 1:
        search_results = balanced_semantic_search(
            query=retrieval_query,
            document_ids=document_ids,
            top_k=top_k
        )
    else:
        search_results = semantic_search(
            query=retrieval_query,
            top_k=top_k,
            document_ids=document_ids
        )
    if not search_results:
        return {
            "answer": (
                "I cannot determine the answer "
                "from the provided documents."
            ),
            "sources": [],
            "retrieved_context": []
        }

    # 2. Build LLM context
    context = build_context(search_results)

    user_prompt = f"""
CONVERSATION HISTORY:

{conversation_history}

RETRIEVED DOCUMENT CONTEXT:

{context}

CURRENT QUESTION:

{question}

Instructions:

Use the conversation history only to understand
references in the current question, such as:

- it
- its
- this paper
- that document
- they
- their

The retrieved document context is the source of truth
for factual claims.

Do not answer factual questions using conversation
history alone.

If the retrieved document context does not contain
enough information, say:

"I cannot determine the answer from the provided documents."
"""

    # 3. Call LLM
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": RAG_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.1
    )

    answer = response.choices[0].message.content

    # 4. Build citations
    sources = build_sources(search_results)

    # 5. Return answer + evidence
    return {
        "answer": answer,
        "sources": sources,
        "retrieved_context": [
            {
                "text": result["text"],
                "document": result["metadata"]["file_name"],
                "page_number": result["metadata"]["page_number"],
                "distance": result["distance"]
            }
            for result in search_results
        ]
    }