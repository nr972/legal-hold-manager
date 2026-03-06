import smtplib
from email.mime.text import MIMEText

from sqlalchemy.orm import Session

from lhm_app.config import EmailMode, settings
from lhm_app.models.simulated_email import SimulatedEmail


def send_email(
    db: Session,
    to_email: str,
    subject: str,
    body: str,
    from_email: str | None = None,
) -> None:
    sender = from_email or settings.smtp_from

    if settings.email_mode == EmailMode.SIMULATION:
        simulated = SimulatedEmail(
            to_email=to_email,
            from_email=sender,
            subject=subject,
            body=body,
        )
        db.add(simulated)
        db.commit()
        return

    msg = MIMEText(body, "plain")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email

    if settings.smtp_use_tls:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
