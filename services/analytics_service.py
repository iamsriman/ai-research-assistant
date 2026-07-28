import uuid
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import (
    Document,
    QueryLog
)


def log_query(
    db: Session,
    session_id: str,
    question: str,
    document_ids: list[str] | None
):
    query_id = str(
        uuid.uuid4()
    )

    if not document_ids:
        db.add(
            QueryLog(
                query_id=query_id,
                session_id=session_id,
                question=question,
                document_id=None
            )
        )

    else:
        for document_id in document_ids:
            db.add(
                QueryLog(
                    query_id=query_id,
                    session_id=session_id,
                    question=question,
                    document_id=document_id
                )
            )

    db.commit()

    return query_id


def get_analytics(db: Session):
    # -------------------------
    # Total documents
    # -------------------------

    total_documents = (
        db.query(Document)
        .count()
    )

    # -------------------------
    # Total chunks
    # -------------------------

    total_chunks = (
        db.query(
            func.coalesce(
                func.sum(Document.total_chunks),
                0
            )
        )
        .scalar()
    )

    # -------------------------
    # Category distribution
    # -------------------------

    category_rows = (
        db.query(
            Document.category,
            func.count(Document.document_id)
        )
        .group_by(Document.category)
        .all()
    )

    category_distribution = {}

    for category, count in category_rows:

        category_name = (
            category
            if category
            else "Unclassified"
        )

        category_distribution[
            category_name
        ] = count

    # -------------------------
    # Total questions
    # -------------------------

    total_questions = (
        db.query(
            func.count(
                func.distinct(
                    QueryLog.query_id
                )
            )
        )
        .scalar()
    )

    # -------------------------
    # Most queried documents
    # -------------------------

    queried_rows = (
        db.query(
            Document.document_id,
            Document.file_name,
            func.count(QueryLog.id).label(
                "query_count"
            )
        )
        .join(
            QueryLog,
            QueryLog.document_id
            == Document.document_id
        )
        .group_by(
            Document.document_id,
            Document.file_name
        )
        .order_by(
            func.count(QueryLog.id).desc()
        )
        .limit(10)
        .all()
    )

    most_queried_documents = [
        {
            "document_id": document_id,
            "file_name": file_name,
            "query_count": query_count
        }
        for (
            document_id,
            file_name,
            query_count
        ) in queried_rows
    ]

    return {
        "total_documents": total_documents,
        "total_chunks": int(total_chunks),
        "category_distribution": category_distribution,
        "total_questions_answered": total_questions,
        "most_queried_documents": most_queried_documents
    }