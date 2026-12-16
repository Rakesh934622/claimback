from email.message import EmailMessage
import os
import smtplib


def send_reminder_email(
    recipient_email: str,
    subject: str,
    body: str,
    attachment_bytes: bytes | None = None,
    attachment_name: str = "claimback-appeal-pack.pdf",
) -> None:
    """Send an appeal pack or deadline reminder to the user via SMTP."""
    host = os.getenv("SMTP_HOST", "localhost")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER", "")
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("SMTP_FROM", user or "noreply@example.com")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient_email
    msg.set_content(body)

    if attachment_bytes is not None:
        msg.add_attachment(
            attachment_bytes,
            maintype="application",
            subtype="pdf",
            filename=attachment_name,
        )

    with smtplib.SMTP(host, port, timeout=15) as server:
        if user and password:
            server.starttls()
            server.login(user, password)
        server.send_message(msg)
