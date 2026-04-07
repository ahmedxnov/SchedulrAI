"""
Configuration module for the scheduling agent.
Loads environment variables and provides configuration settings.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Base paths
    BASE_DIR = Path(__file__).parent
    CREDENTIALS_DIR = BASE_DIR / "credentials"
    LOGS_DIR = BASE_DIR / "logs"
    
    # Email configuration
    EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "gmail")
    GMAIL_CREDENTIALS_FILE = CREDENTIALS_DIR / os.getenv("GMAIL_CREDENTIALS_FILE", "credentials.json")
    GMAIL_TOKEN_FILE = CREDENTIALS_DIR / os.getenv("GMAIL_TOKEN_FILE", "token.json")
    GMAIL_SCOPES = [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.send',
        'https://www.googleapis.com/auth/gmail.modify'
    ]
    
    # Calendar configuration
    CALENDAR_PROVIDER = os.getenv("CALENDAR_PROVIDER", "google")
    CALENDAR_ID = os.getenv("CALENDAR_ID", "primary")
    CALENDAR_SCOPES = [
        'https://www.googleapis.com/auth/calendar.readonly',
        'https://www.googleapis.com/auth/calendar.events'
    ]
    
    # AI configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    AI_MODEL = os.getenv("AI_MODEL", "gpt-4-turbo-preview")
    
    # Notification configuration
    NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL")
    NOTIFICATION_METHOD = os.getenv("NOTIFICATION_METHOD", "email")
    
    # Application settings
    CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "5"))
    TIMEZONE = os.getenv("TIMEZONE", "America/New_York")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        cls.CREDENTIALS_DIR.mkdir(exist_ok=True)
        cls.LOGS_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []
        
        if not cls.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is not set")
        
        if not cls.NOTIFICATION_EMAIL:
            errors.append("NOTIFICATION_EMAIL is not set")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True

# Ensure directories exist
Config.ensure_directories()
