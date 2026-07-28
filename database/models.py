import uuid

from sqlalchemy import Column, DateTime, Integer, String, Text
from datetime import datetime
from sqlalchemy.sql import func

from database.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(
        String,
        unique=True,
        index=True,
        default=lambda: str(uuid.uuid4())
    )

    file_name = Column(String, nullable=False)

    file_path = Column(String, nullable=False)

    upload_timestamp = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    total_pages = Column(Integer, default=0)

    total_chunks = Column(Integer, default=0)

    processing_status = Column(
        String,
        default="PENDING"
    )

    category = Column(String, nullable=True)


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        String,
        unique=True,
        index=True,
        default=lambda: str(uuid.uuid4())
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        String,
        index=True,
        nullable=False
    )

    role = Column(String, nullable=False)

    content = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        String,
        index=True,
        nullable=False
    )

    role = Column(
        String,
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

class QueryLog(Base):
    __tablename__ = "query_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    query_id = Column(
        String,
        index=True,
        nullable=False
    )

    session_id = Column(
        String,
        index=True,
        nullable=False
    )

    question = Column(
        Text,
        nullable=False
    )

    document_id = Column(
        String,
        index=True,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )