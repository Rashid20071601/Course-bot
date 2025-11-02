import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import Config
from database import Database
from handlers import start_router, form_router, admin_router, gift_router
from services import GoogleSheetsService, SMTPService, GiftService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Main application entry point"""
    try:
        # Load configuration
        config = Config()
        logger.info("Configuration loaded successfully")
        
        # Initialize bot and dispatcher
        bot = Bot(token=config.bot_token)
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        
        # Initialize database
        db = Database(config.database_path)
        await db.init_db()
        logger.info("Database initialized")
        
        # Initialize services
        sheets_service = GoogleSheetsService(
            config.google_sheet_id,
            config.google_credentials_file
        )
        await sheets_service.init_service()
        
        smtp_service = SMTPService(
            config.smtp_server,
            config.smtp_port,
            config.smtp_user,
            config.smtp_password,
            config.smtp_from_email
        )
        
        gift_service = GiftService(config.gift_codes)
        logger.info("Services initialized")
        
        # Register routers
        dp.include_router(start_router)
        dp.include_router(form_router)
        dp.include_router(admin_router)
        dp.include_router(gift_router)
        logger.info("Handlers registered")
        
        # Start polling
        logger.info(f"Starting bot for course: {config.course_name}")
        logger.info("Bot is running...")
        
        await dp.start_polling(bot)
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())