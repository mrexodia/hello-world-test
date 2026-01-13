"""Email and notification support for Greeter."""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
from .greeter import Greeter


@dataclass
class EmailConfig:
    """Email configuration."""
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    username: str = ""
    password: str = ""
    from_email: str = ""
    use_tls: bool = True
    
    @classmethod
    def from_env(cls) -> "EmailConfig":
        return cls(
            smtp_host=os.environ.get("SMTP_HOST", "smtp.gmail.com"),
            smtp_port=int(os.environ.get("SMTP_PORT", "587")),
            username=os.environ.get("SMTP_USERNAME", ""),
            password=os.environ.get("SMTP_PASSWORD", ""),
            from_email=os.environ.get("SMTP_FROM", ""),
            use_tls=os.environ.get("SMTP_TLS", "true").lower() == "true",
        )


class EmailNotifier:
    """Send greeting emails."""
    
    def __init__(self, config: Optional[EmailConfig] = None):
        self.config = config or EmailConfig.from_env()
    
    def create_greeting_email(
        self,
        to_name: str,
        language: str = "en",
        use_time: bool = True,
    ) -> tuple[str, str, str]:
        """
        Create a greeting email.
        
        Returns:
            Tuple of (subject, text_body, html_body)
        """
        greeter = Greeter(to_name, language=language)
        greeting = greeter.greet(use_time=use_time)
        
        # Subject
        subject = f"🌍 {greeting}"
        
        # Plain text
        text_body = f"""
{greeting}

---
Sent with ❤️ by Greeter
{datetime.now().strftime("%Y-%m-%d %H:%M")}
        """.strip()
        
        # HTML
        flags = {"en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "de": "🇩🇪", "ja": "🇯🇵"}
        flag = flags.get(language, "🌍")
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: -apple-system, sans-serif; background: #f5f5f5; padding: 40px; }}
        .card {{ background: white; border-radius: 16px; padding: 40px; max-width: 500px; margin: 0 auto; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .greeting {{ font-size: 28px; color: #6366f1; margin-bottom: 20px; }}
        .flag {{ font-size: 48px; margin-bottom: 20px; }}
        .footer {{ color: #666; font-size: 14px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px; }}
    </style>
</head>
<body>
    <div class="card">
        <div class="flag">{flag}</div>
        <div class="greeting">{greeting}</div>
        <div class="footer">
            Sent with ❤️ by Greeter<br>
            {datetime.now().strftime("%Y-%m-%d %H:%M")}
        </div>
    </div>
</body>
</html>
        """.strip()
        
        return subject, text_body, html_body
    
    def send_greeting(
        self,
        to_email: str,
        to_name: str,
        language: str = "en",
        use_time: bool = True,
    ) -> bool:
        """
        Send a greeting email.
        
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.config.username or not self.config.password:
            raise ValueError("SMTP credentials not configured")
        
        subject, text_body, html_body = self.create_greeting_email(
            to_name, language, use_time
        )
        
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.config.from_email or self.config.username
        msg["To"] = to_email
        
        msg.attach(MIMEText(text_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))
        
        try:
            with smtplib.SMTP(self.config.smtp_host, self.config.smtp_port) as server:
                if self.config.use_tls:
                    server.starttls()
                server.login(self.config.username, self.config.password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    def send_bulk_greetings(
        self,
        recipients: List[tuple[str, str]],  # List of (email, name)
        language: str = "en",
    ) -> dict:
        """
        Send greetings to multiple recipients.
        
        Returns:
            Dict with success/failure counts
        """
        results = {"sent": 0, "failed": 0, "errors": []}
        
        for email, name in recipients:
            try:
                if self.send_greeting(email, name, language):
                    results["sent"] += 1
                else:
                    results["failed"] += 1
            except Exception as e:
                results["failed"] += 1
                results["errors"].append({"email": email, "error": str(e)})
        
        return results


class WebhookNotifier:
    """Send greetings via webhooks."""
    
    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url or os.environ.get("WEBHOOK_URL", "")
    
    def send(
        self,
        name: str,
        language: str = "en",
        use_time: bool = False,
        extra_data: dict = None,
    ) -> bool:
        """Send a greeting via webhook."""
        import urllib.request
        import json
        
        if not self.webhook_url:
            raise ValueError("Webhook URL not configured")
        
        greeter = Greeter(name, language=language)
        greeting = greeter.greet(use_time=use_time)
        
        payload = {
            "greeting": greeting,
            "name": name,
            "language": language,
            "time_based": use_time,
            "timestamp": datetime.now().isoformat(),
            **(extra_data or {}),
        }
        
        try:
            req = urllib.request.Request(
                self.webhook_url,
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.status == 200
        except Exception as e:
            print(f"Webhook failed: {e}")
            return False
