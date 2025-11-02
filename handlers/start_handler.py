from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

class RegistrationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_email = State()
    waiting_for_phone = State()

@router.message(Command("start"))
async def start_command(message: types.Message, state: FSMContext):
    """Handle /start command"""
    await state.clear()

    welcome_text = """
👋 Добро пожаловать!

Этот бот поможет вам зарегистрироваться на наш курс.

📝 Для регистрации используйте команду /register
🎁 Есть подарочный код? Используйте /gift
🔍 Админ-панель: /admin
    """

    await message.answer(welcome_text)

@router.message(Command("register"))
async def start_registration(message: types.Message, state: FSMContext):
    """Start registration process"""
    await message.answer("📝 Давайте зарегистрируем вас на курс!\n\nПожалуйста, введите ваше полное имя:")
    await state.set_state(RegistrationStates.waiting_for_name)