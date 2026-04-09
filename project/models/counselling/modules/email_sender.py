import smtplib
from email.message import EmailMessage
import os   # ✅ IMPORTANT

def send_email(pdf_file):

    sender_email = "harih1371@gmail.com"
    receiver_email = "harih1371@gmail.com"

    # Gmail App Password
    password = "kppl csqt tzxj otpi"

    msg = EmailMessage()

    msg["Subject"] = "AI Counselling Report"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    msg.set_content(
        "Dear Counsellor,\n\n"
        "Please find attached the AI-generated student counselling report.\n\n"
        "Regards,\n"
        "AI Counselling System"
    )

    # Attach PDF
    with open(str(pdf_file), "rb") as f:
        file_data = f.read()
        file_name = f.name

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="pdf",
        filename=file_name
    )

    # Send Email
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, password)
        smtp.send_message(msg)

    print("Email sent successfully with PDF report.")

    # 🔥 DELETE PDF AFTER SENDING
    try:
        os.remove(str(pdf_file))
        print("PDF file deleted successfully.")
    except Exception as e:
        print(f"Error deleting file: {e}")