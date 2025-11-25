#!/usr/bin/env python3
import os
import sys
import ssl
import smtplib
from email.message import EmailMessage
from datetime import datetime

LOG_FILE = "log.txt"

def log(message: str) -> None:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    entry = f"[{timestamp}] {message}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)

def get_smtp_settings():
    email = os.environ.get("SMTP_EMAIL")
    password = os.environ.get("SMTP_PASS")
    server = os.environ.get("SMTP_SERVER")
    port = os.environ.get("SMTP_PORT")

    if not email or not password or not server:
        raise EnvironmentError("Secrets لازم: SMTP_EMAIL - SMTP_PASS - SMTP_SERVER")

    try:
        port = int(port) if port else 465
    except ValueError:
        raise ValueError("SMTP_PORT باید عدد باشد")

    return email, password, server, port

def send_email(sender, password, server, port, recipient, subject, body):
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        if port == 465:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(server, port, context=context) as smtp:
                smtp.login(sender, password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(server, port, timeout=20) as smtp:
                smtp.ehlo()
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(sender, password)
                smtp.send_message(msg)

    except Exception as e:
        raise RuntimeError(f"خطا در ارسال: {e}")

def main():
    try:
        # Ask user for the recipient email
        recipient = input("لطفاً آدرس ایمیل گیرنده را وارد کنید: ").strip()
        if not recipient:
            print("آدرس ایمیل گیرنده لازم است.")
            sys.exit(1)

        subject = input("موضوع ایمیل را وارد کنید: ").strip() or "پیام تست"
        print("متن پیام را وارد کنید (برای پایان یک خط خالی بزنید):")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        body = "\n".join(lines) or "سلام! این یک ایمیل تست است."

        sender, password, server, port = get_smtp_settings()
        send_email(sender, password, server, port, recipient, subject, body)

        msg = f"ایمیل با موفقیت به {recipient} ارسال شد"
        print(msg)
        log(msg)

    except Exception as e:
        err = f"ارسال ناموفق: {e}"
        print(err)
        log(err)
        sys.exit(2)

if __name__ == "__main__":
    main()
