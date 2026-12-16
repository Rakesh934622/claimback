from datetime import date
from typing import Literal
from pydantic import BaseModel

Verdict = Literal["INVALID_REJECTION", "LIKELY_VALID", "NEEDS_MORE_EVIDENCE"]


class Facts(BaseModel):
    policy_start: date | None = None
    admission_date: date | None = None
    rejection_reason: str | None = None
    cited_clause: str | None = None
    claim_amount: int | None = None
    continuous_cover: bool | None = None
    fraud_alleged: bool | None = None
    accident: bool | None = None


class Quote(BaseModel):
    text: str
    page: int
    verified: bool


class AuditResult(BaseModel):
    verdict: Verdict
    reasons: list[str]
    quotes: list[Quote]
    open_questions: list[str]
