import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import logging
from typing import Optional
import os

logger = logging.getLogger(__name__)

class SMTPService:
    def __init__(self, smtp_server: str, smtp_port: int, smtp_user: str, 
                 smtp_password: str, smtp_from_email: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.smtp_from_email = smtp_from_email
    
    async def send_course_access_email(self, to_email: str, full_name: str, 
                                     course_name: str, template: str, subject: str) -> bool:
        """Send course access email to student"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Generate temporary password
            password = self._generate_password()
            
            # Format email template
            body = template.format(
                name=full_name,
                email=to_email,
                password=password,
                course_name=course_name
            )
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # Send email
            await aiosmtplib.send(
                msg,
                hostname=self.smtp_server,
                port=self.smtp_port,
                start_tls=True,
                username=self.smtp_user,
                password=self.smtp_password
            )
            
            logger.info(f"Course access email sent to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    async def send_gift_email(self, to_email: str, gift_content: str, 
                            gift_subject: str = "🎁 Ваш подарок!") -> bool:
        """Send gift content via email"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_from_email
            msg['To'] = to_email
            msg['Subject'] = gift_subject
            
            msg.attach(MIMEText(gift_content, 'html', 'utf-8'))
            
            await aiosmtplib.send(
                msg,
                hostname=self.smtp_server,
                port=self.smtp_port,
                start_tls=True,
                username=self.smtp_user,
                password=self.smtp_password
            )
            
            logger.info(f"Gift email sent to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send gift email to {to_email}: {e}")
            return False
    
    def _generate_password(self, length: int = 8) -> str:
        """Generate temporary password for course access"""
        import random
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))