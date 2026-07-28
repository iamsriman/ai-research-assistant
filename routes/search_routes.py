from fastapi import APIRouter, HTTPException, Query

from vector_store.manager import (
    semantic_search,
    keyword_search,
    get_document_chunk_count
)

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.get("/semantic")
def search_documents(
    query: str = Query(..., min_length=1),
    top_k: int = Query(default=5, ge=1, le=20)
):
    try:
        results = semantic_search(
            query=query,
            top_k=top_k
        )

        return {
            "query": query,
            "total_results": len(results),
            "results": results
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Semantic search failed: {str(exc)}"
        )
@router.get("/debug/{document_id}")
def debug_document(document_id: str):
    return get_document_chunk_count(document_id)

@router.get("/keyword")
def search_by_keyword(
    query: str = Query(..., min_length=1),
    top_k: int = Query(default=5, ge=1, le=20)
):
    try:
        results = keyword_search(
            query=query,
            top_k=top_k
        )

        return {
            "search_type": "keyword",
            "query": query,
            "total_results": len(results),
            "results": results
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Keyword search failed: {str(exc)}"
        )