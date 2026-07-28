from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Document
from rag.summarizer import summarize_document
from schemas.analysis import (
    SummaryRequest,
    ComparisonRequest,
    ClassificationRequest
)
from rag.comparator import compare_documents
from ml.predictor import predict_category
from vector_store.manager import get_document_text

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

@router.post("/compare")
def compare(
    request: ComparisonRequest,
    db: Session = Depends(get_db)
):
    unique_ids = list(
        dict.fromkeys(request.document_ids)
    )

    if len(unique_ids) < 2:
        raise HTTPException(
            status_code=400,
            detail="Select at least two different documents."
        )

    # Verify every document exists
    documents = (
        db.query(Document)
        .filter(
            Document.document_id.in_(unique_ids)
        )
        .all()
    )

    if len(documents) != len(unique_ids):
        raise HTTPException(
            status_code=404,
            detail="One or more documents were not found."
        )

    # Verify processing completed
    not_ready = [
        document.file_name
        for document in documents
        if document.processing_status != "COMPLETED"
    ]

    if not_ready:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Some documents are not ready.",
                "documents": not_ready
            }
        )

    try:
        return compare_documents(
            document_ids=unique_ids
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Document comparison failed: {str(exc)}"
        )

@router.post("/classify")
def classify_document(
    request: ClassificationRequest,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.document_id
            == request.document_id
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
            detail="Document processing is not completed."
        )

    try:
        text = get_document_text(
            document.document_id
        )

        if not text:
            raise ValueError(
                "No indexed document text found."
            )

        prediction = predict_category(
            text
        )

        # Store prediction in SQLite
        document.category = prediction[
            "category"
        ]

        db.commit()
        db.refresh(document)

        return {
            "document_id": document.document_id,
            "file_name": document.file_name,
            "category": prediction["category"],
            "confidence": prediction["confidence"]
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {str(exc)}"
        )