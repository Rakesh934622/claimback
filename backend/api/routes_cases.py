import json
import os
import shutil
import time
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session
from api.db import get_db
from api.models import Case, Document, ExtractedFact, QuoteRecord, RuleResult
from api.schemas import AuditResult, Facts
from extraction.pdf_text import extract_pdf_pages
from rules.engine import evaluate_facts
from verifier.quote_verifier import verify_quotes

router = APIRouter(prefix="/cases", tags=["cases"])

UPLOAD_ROOT = Path(os.getenv("UPLOAD_DIR", "./uploads"))
UPLOAD_EXPIRY_HOURS = int(os.getenv("UPLOAD_EXPIRY_HOURS", "24"))


class CreateCaseRequest(BaseModel):
    consent_given: bool


class CreateCaseResponse(BaseModel):
    id: str
    consent_given: bool


def _get_case_or_404(case_id: str, db: Session) -> Case:
    case = db.get(Case, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.post("", response_model=CreateCaseResponse, status_code=201)
def create_case(payload: CreateCaseRequest, db: Session = Depends(get_db)) -> CreateCaseResponse:
    if not payload.consent_given:
        raise HTTPException(status_code=400, detail="Explicit user consent is required.")
    case_id = str(uuid.uuid4())
    case = Case(id=case_id, consent_given=True)
    db.add(case)
    db.commit()
    return CreateCaseResponse(id=case_id, consent_given=True)


@router.post("/{case_id}/documents")
async def upload_documents(
    case_id: str,
    letter: UploadFile = File(...),
    policy: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict:
    _get_case_or_404(case_id, db)

    case_dir = UPLOAD_ROOT / case_id
    case_dir.mkdir(parents=True, exist_ok=True)

    saved: dict[str, str] = {}
    for doc_type, upload in (("letter", letter), ("policy", policy)):
        filename = upload.filename or f"{doc_type}.pdf"
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"{doc_type} must be a PDF file.")
        dest = case_dir / f"{doc_type}.pdf"
        content = await upload.read()
        dest.write_bytes(content)
        try:
            extract_pdf_pages(dest)
        except ValueError as exc:
            dest.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        db.add(Document(case_id=case_id, doc_type=doc_type, file_path=str(dest)))
        saved[doc_type] = str(dest)

    db.commit()
    return {"case_id": case_id, "documents": saved}


@router.patch("/{case_id}/facts", response_model=Facts)
def update_facts(case_id: str, facts: Facts, db: Session = Depends(get_db)) -> Facts:
    _get_case_or_404(case_id, db)

    db.query(ExtractedFact).filter(ExtractedFact.case_id == case_id).delete()
    for field_name, value in facts.model_dump(mode="json").items():
        db.add(
            ExtractedFact(
                case_id=case_id,
                field_name=field_name,
                value=json.dumps(value) if value is not None else None,
                confirmed=True,
            )
        )
    db.commit()
    return facts


@router.post("/{case_id}/audit", response_model=AuditResult)
def run_audit(
    case_id: str,
    candidate_quotes: list[str] | None = None,
    db: Session = Depends(get_db),
) -> AuditResult:
    case = _get_case_or_404(case_id, db)

    rows = db.query(ExtractedFact).filter(ExtractedFact.case_id == case_id).all()
    facts_dict: dict = {}
    for row in rows:
        facts_dict[row.field_name] = json.loads(row.value) if row.value is not None else None
    facts = Facts(**facts_dict)

    result = evaluate_facts(facts)

    policy_doc = (
        db.query(Document)
        .filter(Document.case_id == case_id, Document.doc_type == "policy")
        .first()
    )
    verified_quotes = []
    if policy_doc is not None and candidate_quotes:
        try:
            pages = extract_pdf_pages(policy_doc.file_path)
            verified_quotes = verify_quotes(candidate_quotes, pages)
        except ValueError:
            verified_quotes = []

    case.verdict = result.verdict
    db.query(RuleResult).filter(RuleResult.case_id == case_id).delete()
    for reason in result.reasons:
        db.add(RuleResult(case_id=case_id, rule_id="ENGINE", outcome=result.verdict, reason=reason))

    db.query(QuoteRecord).filter(QuoteRecord.case_id == case_id).delete()
    for q in verified_quotes:
        db.add(QuoteRecord(case_id=case_id, text=q.text, page=q.page, verified=q.verified))
    db.commit()

    return AuditResult(
        verdict=result.verdict,
        reasons=result.reasons,
        quotes=verified_quotes,
        open_questions=result.open_questions,
    )


@router.delete("/{case_id}", status_code=204)
def delete_case(case_id: str, db: Session = Depends(get_db)) -> None:
    """Delete a case, its database records, and all uploaded PDFs."""
    case = _get_case_or_404(case_id, db)
    case_dir = UPLOAD_ROOT / case_id
    if case_dir.exists():
        shutil.rmtree(case_dir, ignore_errors=True)
    db.delete(case)
    db.commit()


def purge_expired_uploads(max_age_hours: int = UPLOAD_EXPIRY_HOURS) -> int:
    """Remove upload directories older than max_age_hours; returns count removed."""
    if not UPLOAD_ROOT.exists():
        return 0
    cutoff = time.time() - (max_age_hours * 3600)
    removed = 0
    for child in UPLOAD_ROOT.iterdir():
        if child.is_dir() and child.stat().st_mtime < cutoff:
            shutil.rmtree(child, ignore_errors=True)
            removed += 1
    return removed
