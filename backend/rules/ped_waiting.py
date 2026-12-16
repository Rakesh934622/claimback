from rules.moratorium import RuleOutcome

RULE_ID = "R2"
RULE_SOURCE = "IRDAI Health Insurance Regulations (PED waiting period capped at 36 months); last_checked=2026-12-16"
MAX_PED_MONTHS = 36


def evaluate_ped_waiting(
    months_of_cover: int,
    continuous_cover: bool | None,
) -> RuleOutcome:
    """Evaluate R2 (Pre-existing disease waiting period, capped at 36 months)."""
    if continuous_cover is not True:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"[{RULE_ID}] Unbroken continuous cover is not confirmed for PED waiting period calculation."
            ],
            open_questions=[
                "Was the policy continuously renewed without breaks, or carried over via portability?"
            ],
        )

    if months_of_cover >= MAX_PED_MONTHS:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="INVALID_REJECTION",
            reasons=[
                f"[{RULE_ID}] Policy has {months_of_cover} months of continuous cover, exceeding the "
                f"maximum {MAX_PED_MONTHS}-month PED waiting period ({RULE_SOURCE})."
            ],
            open_questions=[],
        )

    return RuleOutcome(
        rule_id=RULE_ID,
        verdict="NEEDS_MORE_EVIDENCE",
        reasons=[
            f"[{RULE_ID}] Policy has {months_of_cover} months of cover (< {MAX_PED_MONTHS} months). "
            "Verify the exact policy PED waiting period, portability credit, and whether the claim is "
            "medically linked to the pre-existing condition."
        ],
        open_questions=[
            "Is the claimed treatment directly linked to the pre-existing condition?",
            "What PED waiting period is stated in the policy schedule, and is there prior portability credit?",
        ],
    )
