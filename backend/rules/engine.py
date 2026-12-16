from datetime import date
from api.schemas import AuditResult, Facts
from rules.initial_waiting import evaluate_initial_waiting
from rules.moratorium import evaluate_moratorium
from rules.ped_waiting import evaluate_ped_waiting


def _months_between(start: date, end: date) -> int:
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if end.day < start.day:
        months -= 1
    return max(0, months)


def _days_between(start: date, end: date) -> int:
    return (end - start).days


def evaluate_facts(facts: Facts) -> AuditResult:
    """Run deterministic IRDAI and policy rules against confirmed case facts."""
    missing: list[str] = []
    if facts.policy_start is None:
        missing.append("What is the original policy start date?")
    if facts.admission_date is None:
        missing.append("What is the hospital admission date?")
    if not facts.rejection_reason:
        missing.append("What is the stated rejection reason in the insurer letter?")

    if missing:
        return AuditResult(
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=["Required facts are missing before rules can be evaluated."],
            quotes=[],
            open_questions=missing,
        )

    assert facts.policy_start is not None
    assert facts.admission_date is not None
    assert facts.rejection_reason is not None

    if facts.admission_date < facts.policy_start:
        return AuditResult(
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=["Admission date is earlier than policy start date; please verify dates."],
            quotes=[],
            open_questions=["Confirm the policy start date and admission date."],
        )

    reason_lower = facts.rejection_reason.lower()
    months = _months_between(facts.policy_start, facts.admission_date)
    days = _days_between(facts.policy_start, facts.admission_date)

    if any(k in reason_lower for k in ("initial", "30-day", "30 day")):
        outcome = evaluate_initial_waiting(
            days_since_start=days,
            accident=facts.accident,
            continuous_cover=facts.continuous_cover,
        )
    elif any(k in reason_lower for k in ("non-disclosure", "nondisclosure", "misrepresentation")):
        outcome = evaluate_moratorium(
            months_of_cover=months,
            continuous_cover=facts.continuous_cover,
            fraud_alleged=facts.fraud_alleged,
        )
    elif any(k in reason_lower for k in ("pre-existing", "pre existing", "ped")):
        outcome = evaluate_ped_waiting(
            months_of_cover=months,
            continuous_cover=facts.continuous_cover,
        )
    else:
        return AuditResult(
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"Rejection reason '{facts.rejection_reason}' is outside the supported MVP rules "
                "(R1 Moratorium, R2 PED waiting period, R3 Initial waiting period)."
            ],
            quotes=[],
            open_questions=[
                "Does the rejection involve non-disclosure, PED waiting period, or initial 30-day waiting period?"
            ],
        )

    return AuditResult(
        verdict=outcome.verdict,
        reasons=outcome.reasons,
        quotes=[],
        open_questions=outcome.open_questions,
    )
