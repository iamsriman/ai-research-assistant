from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from services.analytics_service import log_query
from database.database import get_db
from rag.qa import answer_question
from schemas.chat import QuestionRequest
from services.memory_service import (
    format_history,
    get_recent_history,
    save_message,
    clear_session_history
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


router = APIRouter(
    prefix="/chat",
    tags=["RAG Question Answering"]
)


@router.post("/ask")
def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db)
):
    logger.info(
        "Question received | session=%s | documents=%s | question=%s",
        request.session_id,
        request.document_ids,
        request.question
    )

    try:
        previous_messages = get_recent_history(
            db=db,
            session_id=request.session_id
        )

        conversation_history = format_history(
            previous_messages
        )

        result = answer_question(
            question=request.question,
            top_k=request.top_k,
            document_ids=request.document_ids,
            conversation_history=conversation_history
        )

        logger.info(
            "RAG answer generated | session=%s | sources=%s",
            request.session_id,
            len(result.get("sources", []))
        )

        save_message(
            db=db,
            session_id=request.session_id,
            role="user",
            content=request.question
        )

        save_message(
            db=db,
            session_id=request.session_id,
            role="assistant",
            content=result["answer"]
        )

        log_query(
            db=db,
            session_id=request.session_id,
            question=request.question,
            document_ids=request.document_ids
        )

        logger.info(
            "Question completed successfully | session=%s",
            request.session_id
        )

        return {
            "session_id": request.session_id,
            "question": request.question,
            **result
        }

    except Exception as exc:

        logger.exception(
            "Question answering failed | session=%s",
            request.session_id
        )

        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(exc)}"
        )
@router.get("/history/{session_id}")
def get_chat_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    messages = get_recent_history(
        db=db,
        session_id=session_id,
        limit=100
    )

    return {
        "session_id": session_id,
        "messages": [
            {
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at
            }
            for message in messages
        ]
    }


@router.delete("/history/{session_id}")
def delete_chat_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    clear_session_history(
        db=db,
        session_id=session_id
    )

    return {
        "message": "Conversation history cleared.",
        "session_id": session_id
    }