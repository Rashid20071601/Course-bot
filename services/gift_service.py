import os
import logging
from typing import Dict, List, Optional
import aiofiles

logger = logging.getLogger(__name__)

class GiftService:
    def __init__(self, gift_codes: List[str]):
        self.gift_codes = [code.upper() for code in gift_codes]
        self.gifts_path = "gifts"

    def is_valid_code(self, code: str) -> bool:
        """Check if gift code is valid"""
        return code.upper() in self.gift_codes

    async def get_gift_content(self, gift_code: str) -> Optional[Dict[str, str]]:
        """Get gift content for valid code"""
        if not self.is_valid_code(gift_code):
            return None

        code_upper = gift_code.upper()

        # Check for PDF file
        pdf_path = os.path.join(self.gifts_path, f"{code_upper}.pdf")
        if os.path.exists(pdf_path):
            return {
                "type": "pdf",
                "path": pdf_path,
                "message": f"🎁 Ваш подарок по коду {code_upper}! PDF файл прикреплен."
            }

        # Check for text file with links/content
        txt_path = os.path.join(self.gifts_path, f"{code_upper}.txt")
        if os.path.exists(txt_path):
            try:
                async with aiofiles.open(txt_path, 'r', encoding='utf-8') as f:
                    content = await f.read()
                return {
                    "type": "text",
                    "content": content,
                    "message": f"🎁 Ваш подарок по коду {code_upper}!"
                }
            except Exception as e:
                logger.error(f"Error reading gift file {txt_path}: {e}")

        # Default gift message
        return {
            "type": "text",
            "content": self._get_default_gift_message(code_upper),
            "message": f"🎁 Ваш подарок по коду {code_upper}!"
        }

    def _get_default_gift_message(self, code: str) -> str:
        """Get default gift message for code"""
        messages = {
            "PROMO2025": "🎉 Поздравляем! Вы получили скидку 20% на следующий курс!\n\nПромокод: SAVE20\nСрок действия: до 31 декабря 2025",
            "BONUS": "🎁 Бонусный материал!\n\nСсылка на дополнительные материалы:\nhttps://example.com/bonus",
            "GIFT": "🎈 Подарок от нашей команды!\n\nСпециальная ссылка:\nnhttps://example.com/special"
        }
        return messages.get(code, f"🎁 Спасибо за использование кода {code}!")