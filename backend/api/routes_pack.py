from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from api.db import get_db
from api.models import Case, ExtractedFact, QuoteRecord
from pdf.generator import (
    build_gro_letter_text,
    build_ombudsman_annexure_text,
    generate_pdf_bytes,
    is_above_ombudsman_limit,
)

router = APIRouter()


class PackResponse(BaseModel):
    gro_letter: str
    ombudsman_annexure: str
    claim_above_50_lakh: bool


class PdfExportRequest(BaseModel):
    gro_letter: str
    ombudsman_annexure: str


def _load_case_payload(case_id: str, db: Session) -> dict:
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")

    fact_rows: list[ExtractedFact] = case.facts
    facts: dict = {}
    for row in fact_rows:
        if row.field_name == "claim_amount" and row.value is not None:
            facts[row.field_name] = int(row.value)
        elif row.field_name in {"continuous_cover", "fraud_alleged", "accident"}:
            facts[row.field_name] = (
                row.value.lower() == "true" if row.value is not None else None
            )
        else:
            facts[row.field_name] = row.value

    quotes: list[dict] = [
        {"text": q.text, "page": q.page, "verified": q.verified}
        for q in case.quotes
        if isinstance(q, QuoteRecord) and q.verified
    ]
    return {"facts": facts, "quotes": quotes, "claim_number": case_id}


@router.get("/cases/{case_id}/pack", response_model=PackResponse)
def get_appeal_pack(case_id: str, db: Session = Depends(get_db)) -> PackResponse:
    """Return editable GRO appeal letter and Ombudsman annexure for a case."""
    payload = _load_case_payload(case_id, db)
    claim_amount = payload["facts"].get("claim_amount")
    return PackResponse(
        gro_letter=build_gro_letter_text(payload),
        ombudsman_annexure=build_ombudsman_annexure_text(payload),
        claim_above_50_lakh=is_above_ombudsman_limit(claim_amount),
    )


@router.post("/cases/{case_id}/pack/pdf")
def export_appeal_pdf(case_id: str, body: PdfExportRequest) -> Response:
    """Export the edited GRO letter and Ombudsman annexure as a single PDF."""
    pdf_bytes = generate_pdf_bytes(body.gro_letter, body.ombudsman_annexure)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="claimback-{case_id}-appeal.pdf"'
        },
    )
