from rules.moratorium import RuleOutcome

RULE_ID = "R3"
RULE_SOURCE = "Standard Health Policy Initial Waiting Period (30 days); last_checked=2026-12-16"
INITIAL_WAITING_DAYS = 30


def evaluate_initial_waiting(
    days_since_start: int,
    accident: bool | None,
    continuous_cover: bool | None,
) -> RuleOutcome:
    """Evaluate R3 (Initial 30-day waiting period, with accident and renewal guardrails)."""
    if accident is True:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="INVALID_REJECTION",
            reasons=[
                f"[{RULE_ID}] Admission was due to an accident; the initial 30-day waiting period "
                f"does not apply to accidental hospitalization ({RULE_SOURCE})."
            ],
            open_questions=[],
        )

    if days_since_start > INITIAL_WAITING_DAYS:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="INVALID_REJECTION",
            reasons=[
                f"[{RULE_ID}] Admission occurred {days_since_start} days after policy start "
                f"(> {INITIAL_WAITING_DAYS} days), outside the initial waiting period ({RULE_SOURCE})."
            ],
            open_questions=[],
        )

    if accident is None:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"[{RULE_ID}] Admission occurred {days_since_start} days after policy start, "
                "but whether it was an accident is unconfirmed."
            ],
            open_questions=["Was the hospitalization caused by an accident?"],
        )

    if continuous_cover is False:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"[{RULE_ID}] Continuous cover status is false; confirm whether this is a fresh policy "
                "or a renewal/portability case."
            ],
            open_questions=["Is this a first-year policy without prior portability credit?"],
        )

    return RuleOutcome(
        rule_id=RULE_ID,
        verdict="LIKELY_VALID",
        reasons=[
            f"[{RULE_ID}] Admission occurred {days_since_start} days after policy start "
            f"(within the {INITIAL_WAITING_DAYS}-day initial waiting period) and was not an accident "
            f"({RULE_SOURCE})."
        ],
        open_questions=[],
    )
