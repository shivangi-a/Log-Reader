import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# Load config
with open("config.json", "r") as file:
    config = json.load(file)


def send_email(subject, body):
    """
    Sends an email using the settings in config.json
    """

    if not config.get("email_alert_enabled", False):
        print("Email alerts are disabled.")
        return

    try:
        msg = MIMEMultipart()
        msg["From"] = config["sender_email"]
        msg["To"] = config["receiver_email"]
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP(
            config["smtp_server"],
            config["smtp_port"]
        )

        server.starttls()

        server.login(
            config["sender_email"],
            config["sender_password"]
        )

        server.send_message(msg)
        server.quit()

        print("✅ Alert email sent successfully.")

    except Exception as e:
        print(f"❌ Failed to send email: {e}")