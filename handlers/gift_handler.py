from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

class GiftStates(StatesGroup):
    waiting_for_code = State()

@router.message(Command("gift"))
async def gift_command(message: types.Message, state: FSMContext):
    """Handle gift command"""
    await message.answer("🎁 Введите ваш подарочный код:")
    await state.set_state(GiftStates.waiting_for_code)

@router.message(GiftStates.waiting_for_code)
async def process_gift_code(message: types.Message, state: FSMContext):
    """Process gift code input"""
    from config import Config
    from database import Database
    from services import GiftService
    
    code = message.text.strip().upper()
    user_id = message.from_user.id
    user_name = message.from_user.full_name or "Unknown"
    
    try:
        # Initialize services
        config = Config()
        db = Database(config.database_path)
        await db.init_db()
        gift_service = GiftService(config.gift_codes)
        
        # Check if code is valid
        if not gift_service.is_valid_code(code):
            await message.answer("❌ Неверный подарочный код. Проверьте правильность ввода и попробуйте еще раз.")
            await state.clear()
            return
        
        # Check if user already redeemed this code
        already_redeemed = await db.check_gift_redeemed(user_id, code)
        if already_redeemed:
            await message.answer(f"⚠️ Вы уже использовали код {code}. Каждый код можно использовать только один раз.")
            await state.clear()
            return
        
        # Get gift content
        gift_content = await gift_service.get_gift_content(code)
        
        if gift_content:
            # Log redemption
            await db.log_gift_redeemed(user_id, code, user_name)
            
            if gift_content['type'] == 'pdf':
                # Send PDF file
                try:
                    from aiogram.types import FSInputFile
                    pdf_file = FSInputFile(gift_content['path'])
                    await message.answer_document(
                        document=pdf_file,
                        caption=f"🎉 Поздравляем! Код {code} активирован!\n\n🎁 {gift_content['message']}"
                    )
                except Exception as e:
                    await message.answer(f"🎉 Код активирован! {gift_content['message']}\n\n❌ Ошибка отправки файла: {str(e)[:50]}")
            else:
                # Send text gift
                gift_message = f"""
🎉 Поздравляем! Код {code} активирован!

🎁 {gift_content['message']}

{gift_content['content']}

Спасибо за использование нашего сервиса! 💫
                """
                await message.answer(gift_message)
        else:
            await message.answer("❌ Произошла ошибка при обработке подарочного кода.")
            
    except Exception as e:
        await message.answer(f"❌ Произошла ошибка: {str(e)[:100]}...")
    
    await state.clear()