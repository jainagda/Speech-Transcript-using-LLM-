import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr
import os

def send_email(subject: str, html: str, to_email: str) -> str:
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT","587"))
    user = os.getenv("SMTP_USER")
    pw = os.getenv("SMTP_PASS")
    from_email = os.getenv("FROM_EMAIL","noreply@example.com")
    if not (host and user and pw and to_email):
        print("[EMAIL] Missing SMTP config or recipient; printing email to console instead.")
        print("SUBJECT:", subject)
        print("TO:", to_email)
        print("HTML:\n", html)
        return "printed"
    msg = MIMEText(html, "html")
    msg["Subject"] = subject
    msg["From"] = formataddr(("MedChat Assistant", from_email))
    msg["To"] = to_email
    with smtplib.SMTP(host, port) as s:
        s.starttls()
        s.login(user, pw)
        s.sendmail(from_email, [to_email], msg.as_string())
    return "sent"