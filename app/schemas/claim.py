from datetime import date
from typing import Optional, Literal

from pydantic import BaseModel, Field, model_validator


ClaimType = Literal[
    "role",
    "achievement",
    "skill",
    "responsibility",
    "credential",
    "education"
]


class EvidenceSource(BaseModel):
    document_id: str
    span_start: int = Field(ge=0)
    span_end: int = Field(ge=0)
    quote: str

    @model_validator(mode="after")
    def validate_span(self):
        if self.span_end < self.span_start:
            raise ValueError("span_end cannot be less than span_start")
        return self


class ClaimProposal(BaseModel):
    type: ClaimType
    statement: str = Field(min_length=1)
    org: Optional[str] = None
    title: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    source: EvidenceSource


class ClaimProposalRequest(BaseModel):
    user_id: str
    claims: list[ClaimProposal] = Field(min_length=1)


class ClaimEditRequest(BaseModel):
    user_id: str = Field(min_length=1)
    changed_by: str = Field(min_length=1)
    change_reason: Optional[str] = None

    statement: Optional[str] = Field(default=None, min_length=1)
    org: Optional[str] = None
    title: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    proficiency: Optional[str] = None
