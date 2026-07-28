import chromadb
import re
from sentence_transformers import SentenceTransformer

CHROMA_PATH = "chroma_db"
COLLECTION_NAME = "document_chunks"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# Lazy-loaded embedding model
_embedding_model = None


def get_embedding_model():
    """
    Load the SentenceTransformer model only when
    embedding/search functionality is actually used.
    """
    global _embedding_model

    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer

        _embedding_model = SentenceTransformer(
            MODEL_NAME
        )

    return _embedding_model


# Persistent Chroma client
chroma_client = chromadb.PersistentClient(
    path=CHROMA_PATH
)


collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={
        "hnsw:space": "cosine"
    }
)


def add_document_chunks(
    document_id: str,
    file_name: str,
    chunks: list
):
    """
    Generate embeddings for document chunks
    and store them in ChromaDB.
    """

    if not chunks:
        return 0

    texts = [
        chunk["text"]
        for chunk in chunks
        if chunk["text"].strip()
    ]

    valid_chunks = [
        chunk
        for chunk in chunks
        if chunk["text"].strip()
    ]

    if not texts:
        return 0

    # Generate embeddings in batch
    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    ).tolist()

    ids = []
    metadatas = []

    for chunk in valid_chunks:
        chunk_id = chunk["chunk_id"]

        ids.append(
            f"{document_id}_{chunk_id}"
        )

        metadatas.append({
            "document_id": document_id,
            "file_name": file_name,
            "page_number": chunk["page_number"],
            "chunk_id": chunk_id
        })

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(texts)
def semantic_search(
    query: str,
    top_k: int = 5,
    document_ids: list | None = None
):
    """
    Search ChromaDB for chunks semantically
    related to the query.
    """

    if not query.strip():
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    where_filter = None

    if document_ids:
        if len(document_ids) == 1:
            where_filter = {
                "document_id": document_ids[0]
            }
        else:
            where_filter = {
                "document_id": {
                    "$in": document_ids
                }
            }

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": top_k
    }

    if where_filter:
        query_kwargs["where"] = where_filter

    results = collection.query(
        **query_kwargs
    )

    search_results = []

    if not results["ids"] or not results["ids"][0]:
        return search_results

    for index in range(len(results["ids"][0])):

        distance = None

        if results.get("distances"):
            distance = results["distances"][0][index]

        search_results.append({
            "id": results["ids"][0][index],
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": distance
        })

    return search_results

def balanced_semantic_search(
    query: str,
    document_ids: list[str],
    top_k: int = 8
):
    """
    Retrieve chunks from every selected document.

    This prevents one document from occupying all
    top-k retrieval positions.
    """

    if not query.strip():
        return []

    if not document_ids:
        return semantic_search(
            query=query,
            top_k=top_k
        )

    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    # Minimum number of candidates retrieved from each document.
    per_document_k = max(
        3,
        (top_k + len(document_ids) - 1) // len(document_ids)
    )

    all_results = []

    for document_id in document_ids:

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=per_document_k,
            where={
                "document_id": document_id
            }
        )

        if not results["ids"] or not results["ids"][0]:
            continue

        for index in range(len(results["ids"][0])):

            distance = None

            if results.get("distances"):
                distance = results["distances"][0][index]

            all_results.append({
                "id": results["ids"][0][index],
                "text": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": distance
            })

    # Chroma cosine distance:
    # smaller distance = more similar
    all_results.sort(
        key=lambda item: (
            item["distance"]
            if item["distance"] is not None
            else float("inf")
        )
    )

    return all_results
def delete_document_chunks(document_id: str):
    """
    Delete all vector-store chunks belonging to a document.
    """

    collection.delete(
        where={
            "document_id": document_id
        }
    )

def get_document_chunk_count(document_id: str):
    results = collection.get(
        where={
            "document_id": document_id
        }
    )

    return {
        "document_id": document_id,
        "chunk_count": len(results["ids"]),
        "sample_metadata": results["metadatas"][:3],
        "sample_text": results["documents"][:2]
    }

def keyword_search(
    query: str,
    top_k: int = 5,
    document_ids: list[str] | None = None
):
    """
    Perform keyword-based search over indexed document chunks.

    This is useful for exact terms, paper titles,
    acronyms, model names, and technical phrases.
    """

    query = query.strip()

    if not query:
        return []

    # Get chunks from selected documents or all documents
    if document_ids:
        if len(document_ids) == 1:
            results = collection.get(
                where={
                    "document_id": document_ids[0]
                }
            )
        else:
            results = collection.get(
                where={
                    "document_id": {
                        "$in": document_ids
                    }
                }
            )
    else:
        results = collection.get()

    if not results["ids"]:
        return []

    # Normalize query into words
    query_words = re.findall(
        r"\b\w+\b",
        query.lower()
    )

    scored_results = []

    for index, text in enumerate(results["documents"]):

        if not text:
            continue

        text_lower = text.lower()

        score = 0

        # Exact full-query match gets a large bonus
        if query.lower() in text_lower:
            score += 10

        # Score individual keyword matches
        for word in query_words:
            occurrences = text_lower.count(word)

            if occurrences > 0:
                score += occurrences

        if score == 0:
            continue

        scored_results.append({
            "id": results["ids"][index],
            "text": text,
            "metadata": results["metadatas"][index],
            "score": score
        })

    # Higher keyword score = better
    scored_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_results[:top_k]

def get_document_chunks(document_id: str):
    """
    Get all indexed chunks belonging to one document,
    ordered by page number and chunk ID.
    """

    results = collection.get(
        where={
            "document_id": document_id
        }
    )

    if not results["ids"]:
        return []

    chunks = []

    for index in range(len(results["ids"])):
        chunks.append({
            "id": results["ids"][index],
            "text": results["documents"][index],
            "metadata": results["metadatas"][index]
        })

    chunks.sort(
        key=lambda item: (
            item["metadata"]["page_number"],
            item["metadata"]["chunk_id"]
        )
    )

    return chunks

def get_document_text(document_id: str):
    results = collection.get(
        where={
            "document_id": document_id
        }
    )

    documents = results.get(
        "documents",
        []
    )

    metadatas = results.get(
        "metadatas",
        []
    )

    if not documents:
        return ""

    # Keep chunks in page/chunk order
    combined = list(
        zip(documents, metadatas)
    )

    combined.sort(
        key=lambda item: (
            item[1].get("page_number", 0),
            item[1].get("chunk_id", "")
        )
    )

    return "\n\n".join(
        item[0]
        for item in combined
    )