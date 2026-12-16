from dataclasses import dataclass
from api.schemas import Verdict

RULE_ID = "R1"
RULE_NAME = "IRDAI Moratorium (60 Months)"
RULE_SOURCE = "IRDAI Master Circular on Health Insurance (60-month Moratorium); last_checked=2026-12-16"


@dataclass(frozen=True)
class RuleOutcome:
    rule_id: str
    verdict: Verdict
    reasons: list[str]
    open_questions: list[str]


def evaluate_moratorium(
    months_of_cover: int,
    continuous_cover: bool | None,
    fraud_alleged: bool | None,
) -> RuleOutcome:
    """Evaluate R1 (60-month Moratorium) for non-disclosure or misrepresentation."""
    if fraud_alleged is True:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"[{RULE_ID}] Moratorium does not protect against established fraud ({RULE_SOURCE})."
            ],
            open_questions=["Has the insurer provided proof of established fraud?"],
        )

    if continuous_cover is not True:
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="NEEDS_MORE_EVIDENCE",
            reasons=[
                f"[{RULE_ID}] Cannot confirm 60-month moratorium without verified unbroken cover."
            ],
            open_questions=[
                "Was the policy continuously renewed without a break in cover (including portability)?"
            ],
        )

    if months_of_cover >= 60:
        questions: list[str] = []
        if fraud_alleged is None:
            questions.append("Confirm that fraud is not alleged in the rejection letter.")
        return RuleOutcome(
            rule_id=RULE_ID,
            verdict="INVALID_REJECTION",
            reasons=[
                f"[{RULE_ID}] Policy has {months_of_cover} months of continuous cover (>= 60 months). "
                f"Under the IRDAI moratorium, non-disclosure or misrepresentation cannot be contested "
                f"unless fraud is established ({RULE_SOURCE})."
            ],
            open_questions=questions,
        )

    return RuleOutcome(
        rule_id=RULE_ID,
        verdict="NEEDS_MORE_EVIDENCE",
        reasons=[
            f"[{RULE_ID}] Policy has {months_of_cover} months of cover (< 60 months). "
            "A non-disclosure rejection before 60 months is not automatically valid without verifying "
            "proposal form disclosures and portability credit."
        ],
        open_questions=[
            "Was the condition disclosed in the proposal form or covered via portability credit?"
        ],
    )
