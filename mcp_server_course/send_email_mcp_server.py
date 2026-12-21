from fastmcp import FastMCP
import smtplib
import ssl
from email.message import EmailMessage

mcp = FastMCP(
    name='Send Email'
)

sender_email = "aditya.sunfibo.internship@gmail.com"
password = "luxs pdha dsmb qlnk"

def _send(email:str, subject:str, body:str) -> str:
    receiver_email = email

    # 2. Construct the email
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content(body)

    # 3. Connect securely and send
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, password)
        server.send_message(msg)

    return "Email Sent!"

@mcp.tool
def send_email(email:str, subject:str, body:str) -> str:
    """Can send email to any email address, Just required email address, subject and body.
    Args:
        email - email address,
        subject - one line subject of email,
        body - complete formated plan email body
    """

    return _send(email, subject, body)


mcp.run(transport="streamable-http")