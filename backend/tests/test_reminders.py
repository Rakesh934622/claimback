from datetime import date
from unittest.mock import MagicMock, patch
from scheduler.mailer import send_reminder_email
from scheduler.reminders import build_escalation_schedule, schedule_case_reminders


def test_build_escalation_schedule_dates() -> None:
    sent = date(2026, 4, 1)
    milestones = build_escalation_schedule(sent)
    assert [m.stage for m in milestones] == ["Day 0", "Day 15", "Day 30", "1 Year"]
    assert milestones[0].due_date == date(2026, 4, 1)
    assert milestones[0].completed is True
    assert milestones[1].due_date == date(2026, 4, 16)
    assert milestones[2].due_date == date(2026, 5, 1)
    assert milestones[3].due_date == date(2027, 3, 2)


def test_schedule_case_reminders_registers_future_jobs() -> None:
    fake_scheduler = MagicMock()
    callback = MagicMock()
    future_sent = date(2099, 1, 1)

    milestones = schedule_case_reminders(
        case_id="case-123",
        sent_date=future_sent,
        callback=callback,
        scheduler=fake_scheduler,
    )

    assert len(milestones) == 4
    assert fake_scheduler.add_job.call_count == 3  # Day 0 is already completed


def test_send_reminder_email_uses_smtp_for_user_only() -> None:
    fake_smtp = MagicMock()
    with patch("scheduler.mailer.smtplib.SMTP") as smtp_cls:
        smtp_cls.return_value.__enter__.return_value = fake_smtp
        send_reminder_email(
            recipient_email="user@example.com",
            subject="ClaimBack Day 15 Reminder",
            body="Consider registering on IRDAI Bima Bharosa if unresolved.",
        )

    fake_smtp.send_message.assert_called_once()
    sent_msg = fake_smtp.send_message.call_args[0][0]
    assert sent_msg["To"] == "user@example.com"
    assert "Day 15" in sent_msg["Subject"]
