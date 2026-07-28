from sqlalchemy.orm import Session

from database.models import ConversationMessage


MAX_HISTORY_MESSAGES = 10


def save_message(
    db: Session,
    session_id: str,
    role: str,
    content: str
):
    message = ConversationMessage(
        session_id=session_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_recent_history(
    db: Session,
    session_id: str,
    limit: int = MAX_HISTORY_MESSAGES
):
    messages = (
        db.query(ConversationMessage)
        .filter(
            ConversationMessage.session_id
            == session_id
        )
        .order_by(
            ConversationMessage.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    messages.reverse()

    return messages


def format_history(messages: list):
    if not messages:
        return "No previous conversation."

    history = []

    for message in messages:
        role = (
            "User"
            if message.role == "user"
            else "Assistant"
        )

        history.append(
            f"{role}: {message.content}"
        )

    return "\n".join(history)


def clear_session_history(
    db: Session,
    session_id: str
):
    (
        db.query(ConversationMessage)
        .filter(
            ConversationMessage.session_id
            == session_id
        )
        .delete()
    )

    db.commit()