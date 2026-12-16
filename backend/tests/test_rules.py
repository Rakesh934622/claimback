import json
from pathlib import Path
from api.schemas import Facts
from rules.engine import evaluate_facts

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def _load_fixture(name: str) -> dict:
    return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))


def test_ramesh_moratorium_invalid_rejection():
    data = _load_fixture("ramesh.json")
    result = evaluate_facts(Facts(**data["facts"]))
    assert result.verdict == data["expected_verdict"]


def test_priya_initial_waiting_likely_valid():
    data = _load_fixture("priya.json")
    result = evaluate_facts(Facts(**data["facts"]))
    assert result.verdict == data["expected_verdict"]


def test_moratorium_blocked_when_fraud_alleged():
    data = _load_fixture("ramesh.json")
    facts_dict = {**data["facts"], "fraud_alleged": True}
    result = evaluate_facts(Facts(**facts_dict))
    assert result.verdict == "NEEDS_MORE_EVIDENCE"


def test_nondisclosure_before_60_months_needs_more_evidence():
    facts = Facts(
        policy_start="2023-01-01",
        admission_date="2026-01-15",
        rejection_reason="Non-disclosure of diabetes",
        continuous_cover=True,
        fraud_alleged=False,
    )
    result = evaluate_facts(facts)
    assert result.verdict == "NEEDS_MORE_EVIDENCE"


def test_ped_waiting_over_36_months_invalid_rejection():
    facts = Facts(
        policy_start="2022-01-01",
        admission_date="2026-02-01",
        rejection_reason="Pre-existing disease waiting period",
        continuous_cover=True,
    )
    result = evaluate_facts(facts)
    assert result.verdict == "INVALID_REJECTION"


def test_initial_waiting_accident_exception():
    data = _load_fixture("priya.json")
    facts_dict = {**data["facts"], "accident": True}
    result = evaluate_facts(Facts(**facts_dict))
    assert result.verdict == "INVALID_REJECTION"


def test_missing_dates_returns_needs_more_evidence():
    result = evaluate_facts(Facts(rejection_reason="Initial 30-day waiting period"))
    assert result.verdict == "NEEDS_MORE_EVIDENCE"
    assert len(result.open_questions) >= 2


def test_unsupported_reason_returns_needs_more_evidence():
    facts = Facts(
        policy_start="2024-01-01",
        admission_date="2026-01-01",
        rejection_reason="Room rent proportionate deduction",
        continuous_cover=True,
    )
    result = evaluate_facts(facts)
    assert result.verdict == "NEEDS_MORE_EVIDENCE"
