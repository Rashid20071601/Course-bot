import re
from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from datetime import datetime
from handlers.start_handler import RegistrationStates

router = Router()

def is_valid_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def is_valid_phone(phone: str) -> bool:
    """Validate phone format"""
    pattern = r'^[\+]?[1-9][\d]{7,14}$'
    clean_phone = re.sub(r'[\s\-\(\)]', '', phone)
    return re.match(pattern, clean_phone) is not None

@router.message(RegistrationStates.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    """Process full name input"""
    name = message.text.strip()
    if len(name) < 2:
        await message.answer("❌ Пожалуйста, введите корректное имя (минимум 2 символа):")
        return
    
    await state.update_data(full_name=name)
    await message.answer("📧 Отлично! Теперь введите ваш email:")
    await state.set_state(RegistrationStates.waiting_for_email)

@router.message(RegistrationStates.waiting_for_email)
async def process_email(message: types.Message, state: FSMContext):
    """Process email input"""
    email = message.text.strip().lower()
    
    if not is_valid_email(email):
        await message.answer("❌ Пожалуйста, введите корректный email адрес:")
        return
    
    await state.update_data(email=email)
    await message.answer("📱 Введите ваш номер телефона:")
    await state.set_state(RegistrationStates.waiting_for_phone)

@router.message(RegistrationStates.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext):
    """Process phone input and complete registration"""
    from config import Config
    from database import Database
    from services import GoogleSheetsService, SMTPService
    
    phone = message.text.strip()
    
    if not is_valid_phone(phone):
        await message.answer("❌ Пожалуйста, введите корректный номер телефона:")
        return
    
    # Get all form data
    form_data = await state.get_data()
    form_data['phone'] = phone
    form_data['registration_date'] = datetime.now().isoformat()
    
    try:
        # Initialize services
        config = Config()
        db = Database(config.database_path)
        await db.init_db()
        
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
        
        # Save to Google Sheets
        sheets_success = await sheets_service.add_student_data(
            form_data['full_name'],
            form_data['email'],
            form_data['phone'],
            config.course_name,
            form_data['registration_date']
        )
        
        # Send access email
        email_success = await smtp_service.send_course_access_email(
            form_data['email'],
            form_data['full_name'],
            config.course_name,
            config.email_template,
            config.email_subject
        )
        
        # Log email attempt
        await db.log_email_sent(
            form_data['email'],
            form_data['full_name'],
            form_data['phone'],
            config.course_name,
            message.from_user.id,
            'sent' if email_success else 'failed'
        )
        
        if email_success and sheets_success:
            success_message = f"""
✅ Регистрация успешно завершена!

👤 Имя: {form_data['full_name']}
📧 Email: {form_data['email']}
📱 Телефон: {form_data['phone']}

📬 Данные для доступа отправлены на ваш email!

🎁 Не забудьте про подарочные коды! Используйте /gift
            """
        else:
            success_message = f"""
⚠️ Регистрация завершена с предупреждениями

👤 Имя: {form_data['full_name']}
📧 Email: {form_data['email']}
📱 Телефон: {form_data['phone']}

{"❌ Не удалось отправить email" if not email_success else "✅ Email отправлен"}
{"❌ Не удалось сохранить в таблицу" if not sheets_success else "✅ Данные сохранены"}

Обратитесь к администратору для получения доступа.
            """
        
        await message.answer(success_message)
        await state.clear()
        
    except Exception as e:
        await message.answer(f"❌ Произошла ошибка при регистрации: {str(e)[:100]}...")
        await state.clear()