import os
import shutil
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Document
from document_processing.processor import process_pdf
from vector_store.manager import (
    add_document_chunks,
    delete_document_chunks
)
from utils.logger import setup_logger

logger = setup_logger(__name__)



router = APIRouter(
    prefix="/documents",
    tags=["Document Management"]
)

UPLOAD_DIR = "data/raw_documents"

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Validate file
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File name is required."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    # Log upload attempt
    logger.info(
        "Uploading document: %s",
        file.filename
    )

    # 2. Generate unique document ID
    document_id = str(uuid.uuid4())

    safe_filename = os.path.basename(file.filename)
    stored_filename = f"{document_id}_{safe_filename}"

    file_path = os.path.join(
        UPLOAD_DIR,
        stored_filename
    )

    document = None

    try:
        # 3. Save PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(
            "PDF saved successfully: %s",
            document_id
        )

        # 4. Create database record
        document = Document(
            document_id=document_id,
            file_name=safe_filename,
            file_path=file_path,
            processing_status="PENDING"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        # 5. Start PDF processing
        document.processing_status = "PROCESSING"
        db.commit()

        logger.info(
            "Processing document: %s",
            document_id
        )

        # PDF -> extraction -> cleaning -> chunking
        processing_result = process_pdf(file_path)

        indexed_chunks = add_document_chunks(
            document_id=document.document_id,
            file_name=document.file_name,
            chunks=processing_result["chunks"]
        )

        # 6. Update metadata
        document.total_pages = processing_result["total_pages"]
        document.total_chunks = indexed_chunks
        document.processing_status = "COMPLETED"

        db.commit()
        db.refresh(document)

        logger.info(
            "Document processed successfully: %s | pages=%s | chunks=%s",
            document.document_id,
            document.total_pages,
            document.total_chunks
        )

        # 7. Return result
        return {
            "message": "Document uploaded and processed successfully.",
            "document": {
                "document_id": document.document_id,
                "file_name": document.file_name,
                "upload_timestamp": document.upload_timestamp,
                "total_pages": document.total_pages,
                "total_chunks": document.total_chunks,
                "processing_status": document.processing_status,
                "category": document.category
            }
        }

    except Exception as exc:
        db.rollback()

        logger.exception(
            "Document processing failed: %s",
            document_id
        )

        # If DB record already exists, mark processing as failed
        if document is not None and document.id is not None:
            try:
                document.processing_status = "FAILED"
                db.commit()
            except Exception:
                db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to process document: {str(exc)}"
        )


@router.get("")
def list_documents(
    db: Session = Depends(get_db)
):
    documents = (
        db.query(Document)
        .order_by(Document.upload_timestamp.desc())
        .all()
    )

    return {
        "total": len(documents),
        "documents": [
            {
                "document_id": doc.document_id,
                "file_name": doc.file_name,
                "upload_timestamp": doc.upload_timestamp,
                "total_pages": doc.total_pages,
                "total_chunks": doc.total_chunks,
                "processing_status": doc.processing_status,
                "category": doc.category
            }
            for doc in documents
        ]
    }

@router.get("/{document_id}")
def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document.document_id,
        "file_name": document.file_name,
        "upload_timestamp": document.upload_timestamp,
        "total_pages": document.total_pages,
        "total_chunks": document.total_chunks,
        "processing_status": document.processing_status,
        "category": document.category
    }

@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = document.file_path

    try:
        # Remove vectors first
        delete_document_chunks(document_id)

        # Remove physical PDF
        if os.path.exists(file_path):
            os.remove(file_path)

        # Remove database record
        db.delete(document)
        db.commit()

        return {
            "message": "Document deleted successfully.",
            "document_id": document_id
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete document: {str(exc)}"
        )

@router.post("/{document_id}/reprocess")
def reprocess_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(Document.document_id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if not os.path.exists(document.file_path):
        raise HTTPException(
            status_code=404,
            detail="Original PDF file not found."
        )

    try:
        document.processing_status = "PROCESSING"
        db.commit()

        # Process the PDF again
        processing_result = process_pdf(
            document.file_path
        )

        # Delete existing vectors
        delete_document_chunks(
            document.document_id
        )

        # Create new embeddings/vectors
        indexed_chunks = add_document_chunks(
            document_id=document.document_id,
            file_name=document.file_name,
            chunks=processing_result["chunks"]
        )

        # Update metadata
        document.total_pages = processing_result["total_pages"]
        document.total_chunks = indexed_chunks
        document.processing_status = "COMPLETED"

        db.commit()
        db.refresh(document)

        return {
            "message": "Document reprocessed successfully.",
            "document": {
                "document_id": document.document_id,
                "file_name": document.file_name,
                "total_pages": document.total_pages,
                "total_chunks": document.total_chunks,
                "processing_status": document.processing_status,
                "category": document.category
            }
        }

    except Exception as exc:
        db.rollback()

        try:
            document.processing_status = "FAILED"
            db.commit()
        except Exception:
            db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to reprocess document: {str(exc)}"
        )