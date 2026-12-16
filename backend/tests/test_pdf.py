import json
from pathlib import Path
from unittest.mock import MagicMock, patch
from pdf.generator import (
    build_gro_letter_text,
    build_ombudsman_annexure_text,
    generate_pdf_bytes,
    is_above_ombudsman_limit,
    render_appeal_html,
)

FIXTURE_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "ramesh.json"


def _load_ramesh() -> dict:
    data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    data["quotes"] = [
        {
            "text": "After 60 continuous months, no look-back is permitted.",
            "page": 14,
            "verified": True,
        },
        {
            "text": "Unverified quote should never appear.",
            "page": 99,
            "verified": False,
        },
    ]
    return data


def test_gro_letter_includes_only_verified_quotes() -> None:
    letter = build_gro_letter_text(_load_ramesh())
    assert "88412" in letter
    assert "After 60 continuous months" in letter
    assert "Unverified quote should never appear" not in letter


def test_ombudsman_limit_flag() -> None:
    assert is_above_ombudsman_limit(350_000) is False
    assert is_above_ombudsman_limit(5_000_000) is False
    assert is_above_ombudsman_limit(5_000_001) is True

    high_case = _load_ramesh()
    high_case["facts"]["claim_amount"] = 6_000_000
    annexure = build_ombudsman_annexure_text(high_case)
    assert "exceeds ₹50,00,000" in annexure


def test_render_appeal_html_escapes_user_text() -> None:
    html = render_appeal_html("<script>alert(1)</script>", "Annexure & details")
    assert "<script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "Annexure &amp; details" in html


def test_generate_pdf_bytes_calls_weasyprint() -> None:
    fake_html_instance = MagicMock()
    fake_html_instance.write_pdf.return_value = b"%PDF-1.4 mock"
    fake_weasyprint = MagicMock()
    fake_weasyprint.HTML.return_value = fake_html_instance

    with patch.dict("sys.modules", {"weasyprint": fake_weasyprint}):
        pdf_bytes = generate_pdf_bytes("GRO body", "Ombudsman body")

    assert pdf_bytes == b"%PDF-1.4 mock"
    fake_weasyprint.HTML.assert_called_once()
