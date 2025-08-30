
import os
import smtplib
from email.message import EmailMessage
from typing import List, Optional

def send_email_alert(to_emails: List[str], subject: str, body: str) -> None:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    from_email = os.getenv("FROM_EMAIL", smtp_user)

    if not (smtp_user and smtp_pass and from_email):
        raise RuntimeError("SMTP credentials missing: set SMTP_USER, SMTP_PASS, FROM_EMAIL")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = ", ".join(to_emails)
    msg.set_content(body)

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)

def send_sms_alert(to_number: str, body: str) -> None:
    # Optional Twilio integration if creds are provided
    sid = os.getenv("TWILIO_SID")
    token = os.getenv("TWILIO_AUTH")
    from_num = os.getenv("TWILIO_FROM")
    if not (sid and token and from_num):
        raise RuntimeError("Twilio credentials missing: set TWILIO_SID, TWILIO_AUTH, TWILIO_FROM")

    from twilio.rest import Client  # lazy import
    client = Client(sid, token)
    client.messages.create(to=to_number, from_=from_num, body=body)
