from html import escape
from pathlib import Path
from typing import Any

TEMPLATES_DIR = Path(__file__).parent / "templates"
OMBUDSMAN_LIMIT_INR = 5_000_000  # ₹50 lakh


def is_above_ombudsman_limit(claim_amount: int | None) -> bool:
    """Return True when the claim exceeds the ₹50 lakh Ombudsman limit."""
    return claim_amount is not None and claim_amount > OMBUDSMAN_LIMIT_INR


def _load_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


def build_gro_letter_text(case_data: dict[str, Any]) -> str:
    """Build a plain-text GRO appeal letter from confirmed facts and verified quotes."""
    facts = case_data.get("facts", {})
    quotes = [q for q in case_data.get("quotes", []) if q.get("verified")]
    claim_no = case_data.get("claim_number") or "[Claim Number]"
    reason = facts.get("rejection_reason") or "[Stated Rejection Reason]"
    clause = facts.get("cited_clause") or "N/A"
    policy_start = facts.get("policy_start") or "[Policy Start Date]"
    admission_date = facts.get("admission_date") or "[Admission Date]"
    amount = facts.get("claim_amount")
    amount_str = f"₹{amount:,}" if amount is not None else "[Claim Amount]"

    quote_lines = "\n".join(
        f'- "{q["text"]}" (Policy Wording, Page {q["page"]})' for q in quotes
    )
    evidence_block = (
        f"\nSupporting Policy Clauses:\n{quote_lines}\n" if quote_lines else ""
    )

    return (
        "To,\n"
        "The Grievance Redressal Officer,\n"
        "[Insurer Name]\n\n"
        f"Subject: Formal Appeal Against Claim Rejection — Claim No. {claim_no}\n\n"
        "Dear Sir/Madam,\n\n"
        f"I am writing to appeal the rejection of my health insurance claim for {amount_str} "
        f"(Admission Date: {admission_date}) under a policy active since {policy_start}.\n\n"
        f"The rejection letter cites: {reason} (Clause: {clause}).\n"
        "Based on the policy wording and applicable IRDAI regulations, this rejection is contestable.\n"
        f"{evidence_block}\n"
        "I request you to review the claim and issue a reasoned decision within 15 days.\n\n"
        "Sincerely,\n"
        "[Policyholder Name]\n"
        "[Contact Details]\n"
    )


def build_ombudsman_annexure_text(case_data: dict[str, Any]) -> str:
    """Build the Insurance Ombudsman annexure text, flagging if claim > ₹50 lakh."""
    facts = case_data.get("facts", {})
    amount = facts.get("claim_amount")
    amount_str = f"₹{amount:,}" if amount is not None else "[Claim Amount]"
    limit_note = (
        "NOTE: Claim amount exceeds ₹50,00,000 (₹50 lakh), which is above the Insurance "
        "Ombudsman pecuniary limit. Consider seeking formal legal advice."
        if is_above_ombudsman_limit(amount)
        else "Claim amount is within the ₹50,00,000 (₹50 lakh) Insurance Ombudsman limit."
    )

    return (
        "INSURANCE OMBUDSMAN ANNEXURE (Insurance Ombudsman Rules, 2017)\n\n"
        f"1. Claim Number: {case_data.get('claim_number') or '[Claim Number]'}\n"
        f"2. Policy Start Date: {facts.get('policy_start') or '[Not Provided]'}\n"
        f"3. Admission Date: {facts.get('admission_date') or '[Not Provided]'}\n"
        f"4. Claim Amount: {amount_str}\n"
        f"5. Jurisdiction Check: {limit_note}\n"
        f"6. Rejection Reason: {facts.get('rejection_reason') or '[Not Provided]'}\n"
        "7. Prior GRO Complaint Date: [Insert Day 0 Date] (15 days / 1 month elapsed or adverse reply)\n"
    )


def render_appeal_html(
    gro_text: str,
    ombudsman_text: str,
    title: str = "ClaimBack Appeal Pack",
) -> str:
    """Render both appeal documents into a combined printable HTML document."""
    gro_tpl = _load_template("gro_letter.html")
    omb_tpl = _load_template("ombudsman_annexure.html")
    gro_html = gro_tpl.replace("{{BODY}}", escape(gro_text).replace("\n", "<br/>"))
    omb_html = omb_tpl.replace("{{BODY}}", escape(ombudsman_text).replace("\n", "<br/>"))
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'/>"
        f"<title>{escape(title)}</title>"
        "<style>body{font-family:sans-serif;line-height:1.5;color:#111;padding:24px;}"
        ".page-break{page-break-before:always;margin-top:32px;}</style>"
        f"</head><body>{gro_html}<div class='page-break'></div>{omb_html}</body></html>"
    )


def generate_pdf_bytes(gro_text: str, ombudsman_text: str) -> bytes:
    """Render the appeal pack HTML to PDF bytes using WeasyPrint."""
    from weasyprint import HTML

    html = render_appeal_html(gro_text, ombudsman_text)
    return HTML(string=html).write_pdf()
