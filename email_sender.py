import csv
import pandas as pd
import logging
import time
import os
import smtplib

import email.message

import config

# Create Logs Folder
if not os.path.exists('logs'):
    os.mkdir('logs')

# Logging
logging.basicConfig(
    filename="logs/email_log.txt",
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Read Email Template
with open("email_template.txt", "r", encoding="utf-8") as file:
    template = file.read()

# Read CSV File
recipients = pd.read_csv("recipients.csv")

# Gmail Login
server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
server.starttls()

try:
    server.login(config.EMAIL, config.APP_PASSWORD)
    print("Logged in successfully.\n")
except Exception as e:
    print("Login Failed")
    print(e)
    exit()

# Attachment Path
attachment_path = "attachment.pdf"

# Send Emails
for index, row in recipients.iterrows():
    name = row["Name"]
    receiver = row["Email"]

    body = template.format(name=name)

    message = email.message.EmailMessage()

    message["Subject"] = "Python Email Sender Bot"
    message["From"] = config.EMAIL
    message["To"] = receiver

    message.set_content(body)

    # Add Attachment
    if os.path.exists(attachment_path):
        with open(attachment_path, "rb") as file:
            message.add_attachment(
                file.read(),
                maintype="application",
                subtype="octet-stream",
                filename=os.path.basename(attachment_path)
            )

    sent = False

    # Retry Logic
    for attempt in range(3):
        try:
            server.send_message(message)
            print(f"Email sent to {name}")
            logging.info(f"SUCCESS -> {receiver}")
            sent = True
            break
        except Exception as e:
            print(f"Retry {attempt + 1} for {receiver}")
            logging.error(f"Retry {attempt + 1} for {receiver}: {e}")
            time.sleep(2)

    if not sent:
        logging.error(f"FAILED -> {receiver}")

server.quit()

print("\nAll Emails Sent Successfully!")



