from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Document
from rag.summarizer import summarize_document
from schemas.analysis import SummaryRequest


router = APIRouter(
    prefix="/analysis",
    tags=["Document Analysis"]
)


@router.post("/summarize")
def summarize(
    request: SummaryRequest,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.document_id == request.document_id
        )
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if document.processing_status != "COMPLETED":
        raise HTTPException(
            status_code=400,
            detail="Document is not ready for summarization."
        )

    try:
        return summarize_document(
            document_id=request.document_id,
            summary_type=request.summary_type
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Document summarization failed: {str(exc)}"
        )