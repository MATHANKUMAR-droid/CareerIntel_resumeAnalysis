
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


# ============================================================
# 1. EVIDENCE SOURCE
# ============================================================

class EvidenceSource(BaseModel):
    document_id: str

    span_start: int = Field(ge=0)
    span_end: int = Field(ge=0)

    quote: str = Field(min_length=1)

    @model_validator(mode="after")
    def valid_span(self):
        if self.span_end <= self.span_start:
            raise ValueError(
                "span_end must be greater than span_start"
            )

        if self.span_end - self.span_start != len(self.quote):
            raise ValueError(
                "Evidence quote length must equal span length"
            )

        return self


# ============================================================
# 2. RESUME CLAIM PROPOSAL
# ============================================================

class ClaimProposal(BaseModel):

    claim_id: Optional[str] = None

    type: Literal[
        "role",
        "achievement",
        "skill",
        "responsibility",
        "credential",
        "education",
        "domain_expertise"
    ]

    statement: str = Field(min_length=1)

    # Organization and position information
    org: Optional[str] = None
    title: Optional[str] = None

    # Employment or education dates
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    # Additional structured information
    qualification: Optional[str] = None
    metric_value: Optional[str] = None

    confidence: Literal[
        "high",
        "medium",
        "low"
    ] = "medium"

    source: EvidenceSource


# ============================================================
# 3. RESUME CONTACT INFORMATION
# ============================================================

class ResumeContact(BaseModel):

    emails: list[str] = Field(default_factory=list)

    phones: list[str] = Field(default_factory=list)


# ============================================================
# 4. RESUME EXTRACTION RESPONSE
# ============================================================

class ResumeExtraction(BaseModel):

    document_id: str

    claims: list[ClaimProposal] = Field(
        default_factory=list
    )

    contact: ResumeContact = Field(
        default_factory=ResumeContact
    )

    parsing_warnings: list[str] = Field(
        default_factory=list
    )


# ============================================================
# 5. JOB REQUIREMENT
# ============================================================

class JobRequirement(BaseModel):

    requirement_id: str

    text: str = Field(min_length=1)

    category: Literal[
        "experience",
        "leadership",
        "domain",
        "skills",
        "location",
        "salary",
        "other"
    ]

    priority: Literal[
        "essential",
        "preferred"
    ]

    # Exact evidence from the original job description
    source_text: str = Field(min_length=1)

    source_start: int = Field(ge=0)

    source_end: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_source_span(self):

        if self.source_end <= self.source_start:
            raise ValueError(
                "source_end must be greater than source_start"
            )

        if (
            self.source_end - self.source_start
            != len(self.source_text)
        ):
            raise ValueError(
                "Job requirement source span length "
                "must equal source_text length"
            )

        return self


# ============================================================
# 6. NORMALIZED JOB
# ============================================================

class NormalizedJob(BaseModel):

    job_id: str

    title: Optional[str] = None

    organization: Optional[str] = None

    location: Optional[str] = None

    salary: Optional[str] = None

    requirements: list[JobRequirement] = Field(
        default_factory=list
    )

    normalized_text: str

    normalization_version: str = "1.0"


# ============================================================
# 7. ASSESSMENT CATEGORY
# ============================================================

class AssessmentCategory(BaseModel):

    category: str

    status: Literal[
        "supported",
        "partially_supported",
        "not_evidenced",
        "unknown",
        "constraint"
    ]

    explanation: str

    supporting_claim_ids: list[str] = Field(
        default_factory=list
    )


# ============================================================
# 8. ASSESSMENT RESULT
# ============================================================

class AssessmentResult(BaseModel):

    candidate_id: str

    job_id: str

    constraints: list[dict] = Field(
        default_factory=list
    )

    constraint_gate: Literal[
        "clear",
        "blocked",
        "needs_information"
    ]

    categories: list[AssessmentCategory] = Field(
        default_factory=list
    )

    overall_explanation: str

    # Intentionally no weighted numerical score
    score: None = None
