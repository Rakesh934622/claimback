import json
from pathlib import Path
import fitz
from fastapi.testclient import TestClient
from api.db import Base, engine
from api.main import app
from api.routes_cases import purge_expired_uploads

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def _make_pdf(path: Path, text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    path.write_bytes(data)
    return data


def test_end_to_end_case_audit_and_delete(tmp_path, monkeypatch):
    monkeypatch.setattr("api.routes_cases.UPLOAD_ROOT", tmp_path)
    Base.metadata.create_all(bind=engine)
    client = TestClient(app)

    # Consent is required
    res_no_consent = client.post("/cases", json={"consent_given": False})
    assert res_no_consent.status_code == 400

    # Create case with consent
    res_create = client.post("/cases", json={"consent_given": True})
    assert res_create.status_code == 201
    case_id = res_create.json()["id"]

    # Upload PDFs
    letter_bytes = _make_pdf(tmp_path / "l.pdf", "Claim rejected for non-disclosure of hypertension.")
    policy_bytes = _make_pdf(
        tmp_path / "p.pdf",
        "After 60 continuous months of cover, non-disclosure cannot be contested.",
    )
    res_upload = client.post(
        f"/cases/{case_id}/documents",
        files={
            "letter": ("letter.pdf", letter_bytes, "application/pdf"),
            "policy": ("policy.pdf", policy_bytes, "application/pdf"),
        },
    )
    assert res_upload.status_code == 200

    # Confirm Ramesh fixture facts
    ramesh = json.loads((FIXTURES_DIR / "ramesh.json").read_text(encoding="utf-8"))
    res_facts = client.patch(f"/cases/{case_id}/facts", json=ramesh["facts"])
    assert res_facts.status_code == 200

    # Run audit with one valid quote and one misquote
    res_audit = client.post(
        f"/cases/{case_id}/audit",
        json=[
            "After 60 continuous months of cover, non-disclosure cannot be contested.",
            "Fabricated quote not in policy.",
        ],
    )
    assert res_audit.status_code == 200
    body = res_audit.json()
    assert body["verdict"] == "INVALID_REJECTION"
    assert len(body["quotes"]) == 1
    assert body["quotes"][0]["verified"] is True

    # Delete case and verify cleanup
    res_del = client.delete(f"/cases/{case_id}")
    assert res_del.status_code == 204
    assert not (tmp_path / case_id).exists()
    assert purge_expired_uploads(max_age_hours=0) == 0
