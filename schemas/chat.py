from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):

    session_id: str = Field(
        ...,
        min_length=1
    )

    question: str = Field(
        ...,
        min_length=1
    )

    document_ids: list[str] | None = None

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )