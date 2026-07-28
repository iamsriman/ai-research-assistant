from typing import Literal

from pydantic import BaseModel, Field


class SummaryRequest(BaseModel):
    document_id: str

    summary_type: Literal[
        "executive",
        "technical",
        "bullet",
        "key_takeaways"
    ] = "executive"


class ComparisonRequest(BaseModel):
    document_ids: list[str] = Field(
        ...,
        min_length=2
    )

class ClassificationRequest(BaseModel):
    document_id: str