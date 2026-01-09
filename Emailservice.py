# EmailService.py
import smtplib
import os
import urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from googlesheet import update_email_sent
import sys
import io

# -----------------------------
# Fix console encoding for emojis
# -----------------------------
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# -----------------------------
# Email Configuration
# -----------------------------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

EMAIL_ADDRESS = "kkmjpaibot@gmail.com"     # Sender email
EMAIL_PASSWORD = "xtcz rcwz jixf ugnp"     # Gmail App Password

AGENT_PHONE = "60168357258"  # Agent WhatsApp number (Malaysia)

# -----------------------------
# Send Campaign 3 Email (HTML) with PDF attachment
# -----------------------------
def send_campaign3_email(session):
    """
    Sends retirement planning summary email (HTML) with Benefits.pdf attached.
    Updates Email_sent timestamp ONLY after successful send.
    """

    recipient = session.get("email", "").strip()
    name = session.get("name", "").strip()

    if not recipient:
        print("❌ No email found in session. Email not sent.")
        return False

    # -----------------------------
    # Build WhatsApp pre-filled message
    # -----------------------------
    pre_filled_message = f"Hi, I am {name}. I want to learn more about the Legacy Insurance."
    encoded_message = urllib.parse.quote(pre_filled_message)
    AGENT_WHATSAPP = f"https://wa.me/{AGENT_PHONE}?text={encoded_message}"

    # -----------------------------
    # Build Email
    # -----------------------------
    msg = MIMEMultipart("mixed")  # 'mixed' allows attachments
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = recipient
    msg["Subject"] = "Your Retirement Planning Summary"

    # HTML Body
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Retirement Summary</title>
        <style>
            body {{
                margin:0;
                padding:0;
                background-color:#f4f6f8;
                font-family: 'Segoe UI', Arial, sans-serif;
            }}
            .container {{
                max-width: 600px;
                margin: 40px auto;
                background-color: #ffffff;
                border-radius: 16px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                overflow: hidden;
            }}
            .header {{
                background: linear-gradient(135deg,#2563eb,#1e40af);
                color: #ffffff;
                text-align: center;
                padding: 30px 20px;
            }}
            .header h1 {{
                margin: 0;
                font-size: 24px;
            }}
            .header p {{
                margin: 6px 0 0;
                font-size: 14px;
                opacity: 0.85;
            }}
            .content {{
                padding: 30px 25px;
                color: #1f2937;
                line-height: 1.6;
            }}
            .info-table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
                font-size: 14px;
            }}
            .info-table td {{
                padding: 8px 6px;
                border-bottom: 1px solid #e5e7eb;
            }}
            .info-table tr:last-child td {{
                border-bottom: none;
            }}
            .whatsapp-btn {{
                display: inline-block;
                background: linear-gradient(135deg,#22c55e,#16a34a);
                color:#ffffff !important;
                text-decoration:none;
                padding:14px 28px;
                border-radius:8px;
                font-weight:bold;
                font-size:15px;
                transition: all 0.3s ease;
            }}
            .whatsapp-btn:hover {{
                transform: scale(1.05);
            }}
            .footer {{
                background-color:#f1f5f9;
                text-align:center;
                padding:18px 12px;
                font-size:12px;
                color:#64748b;
            }}
            @media only screen and (max-width: 620px) {{
                .container {{ margin: 20px; }}
                .header h1 {{ font-size: 20px; }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <!-- Header -->
            <div class="header">
                <h1>Your Retirement Planning Summary</h1>
                <p>Prepared just for you</p>
            </div>

            <!-- Content -->
            <div class="content">
                <p>Hi <strong>{name}</strong>,</p>
                <p>Thank you for using our retirement planning tool. Here’s a summary of your details:</p>

                <!-- Info Table -->
                <table class="info-table">
                    <tr><td><strong>Name</strong></td><td>{session.get('name')}</td></tr>
                    <tr><td><strong>Date of Birth</strong></td><td>{session.get('dob')}</td></tr>
                    <tr><td><strong>Age</strong></td><td>{session.get('age')}</td></tr>
                    <tr><td><strong>Retirement Age</strong></td><td>{session.get('retirement_age')}</td></tr>
                    <tr><td><strong>Monthly Need</strong></td><td>RM {session.get('monthly')}</td></tr>
                    <tr><td><strong>EPF / Savings</strong></td><td>RM {session.get('epf')}</td></tr>
                    <tr><td><strong>Monthly Saving</strong></td><td>RM {session.get('contribution')}</td></tr>
                    <tr><td><strong>Phone</strong></td><td>{session.get('phone')}</td></tr>
                    <tr><td><strong>Email</strong></td><td>{session.get('email')}</td></tr>
                </table>

                <p>Would you like to speak with our agent for personalised advice?</p>

                <!-- WhatsApp Button -->
                <div style="text-align:center; margin:30px 0;">
                    <a href="{AGENT_WHATSAPP}" class="whatsapp-btn">
                        💬 Contact via WhatsApp
                    </a>
                </div>

                <p style="font-size:14px; color:#6b7280;">
                    Thank you & have a great day.<br>
                    <strong>Retirement Planning Team</strong>
                </p>
            </div>

            <!-- Footer -->
            <div class="footer">
                This email was generated automatically. If you have any questions, feel free to contact our agent.
            </div>
        </div>
    </body>
    </html>
    """
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    # -----------------------------
    # Attach PDF
    # -----------------------------
    pdf_filename = "Benefits.pdf"  # Ensure the file exists in the same folder
    if os.path.exists(pdf_filename):
        with open(pdf_filename, "rb") as f:
            part = MIMEBase("application", "pdf")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={pdf_filename}",
            )
            msg.attach(part)
        print("✅ Attached Benefits.pdf")
    else:
        print("❌ PDF file Benefits.pdf not found. No attachment added.")

    # -----------------------------
    # Send Email
    # -----------------------------
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        print(f"✅ Email successfully sent to {recipient}")

        # -----------------------------
        # Update Google Sheet
        # -----------------------------
        update_email_sent(recipient)
        print(f"✅ Email_sent timestamp updated for {recipient}")

        return True

    except Exception as e:
        print("❌ Email sending failed")
        print(e)
        return False
