from environs import Env
from dataclasses import dataclass, field
from typing import List, Optional

env = Env()
env.read_env()

@dataclass
class Config:
    # Telegram Bot Settings
    bot_token: str = env.str("BOT_TOKEN", "DEMO_TOKEN_NOT_SET")
    admin_id: int = env.int("ADMIN_ID", 123456789)
    
    # Course Settings
    course_name: str = env.str("COURSE_NAME", "Онлайн курс")
    welcome_message: str = env.str("WELCOME_MESSAGE", "Добро пожаловать на наш курс!")
    
    # SMTP Settings
    smtp_server: str = env.str("SMTP_SERVER", "smtp.gmail.com")
    smtp_port: int = env.int("SMTP_PORT", 587)
    smtp_user: str = env.str("SMTP_USER", "demo@example.com")
    smtp_password: str = env.str("SMTP_PASSWORD", "demo_password")
    smtp_from_email: str = env.str("SMTP_FROM_EMAIL", "")
    
    # Google Sheets Settings
    google_sheet_id: str = env.str("GOOGLE_SHEET_ID", "demo_sheet_id")
    google_credentials_file: Optional[str] = env.str("GOOGLE_CREDENTIALS_FILE", "")
    
    # Database Settings
    database_path: str = env.str("DATABASE_PATH", "database/bot.db")
    
    # Gift Code Settings  
    gift_codes: List[str] = field(default_factory=lambda: env.list("GIFT_CODES", ["PROMO2025", "BONUS", "GIFT"]))
    
    # Email Templates
    email_subject: str = env.str("EMAIL_SUBJECT", f"Доступ к курсу: {course_name}")
    email_template: str = env.str("EMAIL_TEMPLATE", """
    Здравствуйте, {name}!
    
    Спасибо за регистрацию на наш курс "{course_name}".
    
    Ваши данные для входа:
    Логин: {email}
    Пароль: {password}
    
    Ссылка на курс: https://example.com/course
    
    С уважением,
    Команда курса
    """)
    
    def __post_init__(self):
        if not self.smtp_from_email:
            self.smtp_from_email = self.smtp_user