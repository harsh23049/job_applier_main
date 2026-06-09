"""
Email sending utilities for application automation
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from typing import Dict, Optional, List
import logging

from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailSender:
    """Handle email sending for job applications"""
    
    def __init__(self):
        self.smtp_server = settings.smtp_server
        self.smtp_port = settings.smtp_port
        self.email = settings.smtp_email
        self.password = settings.smtp_password
    
    def send_application_email(self, 
                             to_email: str, 
                             subject: str, 
                             body: str,
                             resume_path: Optional[str] = None,
                             cover_letter: Optional[str] = None) -> Dict:
        """Send job application email"""
        
        try:
            # Create message
            message = MIMEMultipart()
            message["From"] = self.email
            message["To"] = to_email
            message["Subject"] = subject
            
            # Add body
            if cover_letter:
                # If cover letter provided, use it as main body
                message.attach(MIMEText(cover_letter, "plain"))
                if body and body != cover_letter:
                    message.attach(MIMEText(f"\n\n{body}", "plain"))
            else:
                message.attach(MIMEText(body, "plain"))
            
            # Attach resume if provided
            if resume_path and os.path.exists(resume_path):
                self._attach_file(message, resume_path)
            
            # Send email with secure SSL context
            context = ssl.create_default_context()
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
                
                text = message.as_string()
                server.sendmail(self.email, to_email, text)
            
            return {
                "success": True,
                "message": "Email sent successfully",
                "to": to_email,
                "subject": subject
            }
            
        except smtplib.SMTPAuthenticationError:
            error_msg = "SMTP authentication failed. Check email credentials."
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
            
        except smtplib.SMTPRecipientsRefused:
            error_msg = f"Recipient email address {to_email} was refused."
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
            
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            logger.error(error_msg)
            return {"success": False, "error": error_msg}
    
    def _attach_file(self, message: MIMEMultipart, file_path: str) -> None:
        """Attach file to email message"""
        try:
            with open(file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            
            filename = os.path.basename(file_path)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            
            message.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to attach file {file_path}: {e}")
            raise
    
    def validate_configuration(self) -> Dict:
        """Validate email configuration"""
        if not self.email or not self.password:
            return {
                "valid": False,
                "error": "Email credentials not configured"
            }
        
        try:
            context = ssl.create_default_context()
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
            
            return {"valid": True, "message": "Email configuration is valid"}
            
        except Exception as e:
            return {"valid": False, "error": f"Email configuration error: {str(e)}"}
    
    @staticmethod
    def generate_application_email(job_title: str, 
                                 company: str, 
                                 applicant_name: str,
                                 cover_letter: Optional[str] = None) -> Dict[str, str]:
        """Generate application email subject and body"""
        
        subject = f"Application for {job_title} Position - {applicant_name}"
        
        if cover_letter:
            body = cover_letter
        else:
            body = f"""Dear Hiring Manager,

I am writing to express my interest in the {job_title} position at {company}. 

I have attached my resume for your review and would welcome the opportunity to discuss how my skills and experience align with your team's needs.

Thank you for your time and consideration. I look forward to hearing from you.

Best regards,
{applicant_name}"""
        
        return {
            "subject": subject,
            "body": body
        }
    
    def send_test_email(self, to_email: str) -> Dict:
        """Send test email to verify configuration"""
        subject = "Test Email - Resume Optimizer"
        body = """This is a test email from the Smart Resume Optimizer & Job Matcher application.

If you receive this email, your email configuration is working correctly.

Best regards,
Smart Resume Optimizer System"""
        
        return self.send_application_email(to_email, subject, body)
