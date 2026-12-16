from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Callable


@dataclass(frozen=True)
class EscalationMilestone:
    stage: str
    trigger: str
    action: str
    due_date: date
    completed: bool = False


def build_escalation_schedule(sent_date: date) -> list[EscalationMilestone]:
    """Compute the IRDAI escalation schedule from the GRO send date (Day 0)."""
    return [
        EscalationMilestone(
            stage="Day 0",
            trigger="Appeal sent to Grievance Redressal Officer (GRO)",
            action="Keep proof of delivery and complaint reference number.",
            due_date=sent_date,
            completed=True,
        ),
        EscalationMilestone(
            stage="Day 15",
            trigger="No resolution from insurer",
            action="Register complaint on IRDAI's Bima Bharosa portal (insurer has 14 days).",
            due_date=sent_date + timedelta(days=15),
        ),
        EscalationMilestone(
            stage="Day 30",
            trigger="Adverse reply or one month with no reply",
            action="Prepare and file the Insurance Ombudsman pack.",
            due_date=sent_date + timedelta(days=30),
        ),
        EscalationMilestone(
            stage="1 Year",
            trigger="Ombudsman filing deadline (remind 30 days ahead)",
            action="File with the Insurance Ombudsman before the 1-year deadline expires.",
            due_date=sent_date + timedelta(days=335),
        ),
    ]


def schedule_case_reminders(
    case_id: str,
    sent_date: date,
    callback: Callable[[str, str], None],
    scheduler: object | None = None,
) -> list[EscalationMilestone]:
    """Register future escalation reminders on an APScheduler instance."""
    milestones = build_escalation_schedule(sent_date)
    if scheduler is None:
        from apscheduler.schedulers.background import BackgroundScheduler

        scheduler = BackgroundScheduler()

    now = datetime.now(timezone.utc)
    for item in milestones:
        if item.completed:
            continue
        run_at = datetime.combine(item.due_date, datetime.min.time(), tzinfo=timezone.utc)
        if run_at <= now:
            continue
        scheduler.add_job(
            callback,
            trigger="date",
            run_date=run_at,
            args=[case_id, item.stage],
            id=f"{case_id}:{item.stage}",
            replace_existing=True,
        )
    return milestones
