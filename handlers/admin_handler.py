from aiogram import Router, types
from aiogram.filters import Command
from config import Config
from datetime import datetime

router = Router()

@router.message(Command("admin"))
async def admin_panel(message: types.Message):
    """Admin panel access"""
    config = Config()
    if message.from_user.id != config.admin_id:
        await message.answer("❌ У вас нет доступа к админ-панели.")
        return

    admin_text = """
👨‍💼 Админ-панель

Доступные команды:
📊 /logs - Просмотр логов отправки писем
🔍 /search email@example.com - Поиск по email
📮 /resend email@example.com - Повторная отправка письма
📈 /stats - Статистика
    """

    await message.answer(admin_text)

@router.message(Command("logs"))
async def view_logs(message: types.Message):
    """View email logs"""
    from database import Database

    config = Config()
    if message.from_user.id != config.admin_id:
        return

    try:
        db = Database(config.database_path)
        await db.init_db()
        logs = await db.get_email_logs(limit=10)

        if not logs:
            await message.answer("📊 Логи отправки писем пусты.")
            return

        log_text = "📊 Последние логи отправки писем:\n\n"
        for log in logs:
            status_emoji = "✅" if log['status'] == 'sent' else "❌"
            log_text += f"{status_emoji} {log['sent_at'][:16]}\n"
            log_text += f"   👤 {log['full_name']}\n"
            log_text += f"   📧 {log['email']}\n"
            log_text += f"   📱 {log['phone']}\n"
            log_text += f"   📚 {log['course_name']}\n\n"

        await message.answer(log_text[:4000])  # Telegram message limit

    except Exception as e:
        await message.answer(f"❌ Ошибка при получении логов: {str(e)[:100]}")

@router.message(Command("stats"))
async def view_stats(message: types.Message):
    """View statistics"""
    from database import Database
    import sqlite3

    config = Config()
    if message.from_user.id != config.admin_id:
        return

    try:
        db = Database(config.database_path)
        await db.init_db()

        # Get accurate statistics using SQL COUNT queries
        import aiosqlite
        async with aiosqlite.connect(config.database_path) as conn:
            # Total applications
            cursor = await conn.execute("SELECT COUNT(*) FROM email_logs")
            total_result = await cursor.fetchone()
            total_emails = total_result[0] if total_result else 0

            # Successful emails
            cursor = await conn.execute("SELECT COUNT(*) FROM email_logs WHERE status = 'sent'")
            success_result = await cursor.fetchone()
            successful_emails = success_result[0] if success_result else 0

            # Gift redemptions
            cursor = await conn.execute("SELECT COUNT(*) FROM gift_redemptions")
            gift_count_result = await cursor.fetchone()
            gift_count = gift_count_result[0] if gift_count_result else 0

            # Today's emails
            today = datetime.now().date().isoformat()
            cursor = await conn.execute("SELECT COUNT(*) FROM email_logs WHERE date(sent_at) = ?", (today,))
            today_result = await cursor.fetchone()
            today_emails = today_result[0] if today_result else 0

        stats_text = f"""
📈 Статистика

📝 Всего заявок: {total_emails}
📧 Успешно отправлено писем: {successful_emails}
❌ Неудачных отправок: {total_emails - successful_emails}
🎁 Использовано кодов: {gift_count}
📅 За сегодня: {today_emails}
        """

        await message.answer(stats_text)

    except Exception as e:
        await message.answer(f"❌ Ошибка при получении статистики: {str(e)[:100]}")

@router.message(lambda message: message.text and message.text.startswith('/search '))
async def search_command(message: types.Message):
    """Search by email"""
    from database import Database

    config = Config()
    if message.from_user.id != config.admin_id:
        return

    try:
        email_query = message.text[8:].strip()  # Remove '/search '
        if not email_query:
            await message.answer("Использование: /search email@example.com")
            return

        db = Database(config.database_path)
        await db.init_db()
        results = await db.search_by_email(email_query)

        if not results:
            await message.answer(f"📧 Заявки с email '{email_query}' не найдены.")
            return

        search_text = f"🔍 Результаты поиска для '{email_query}':\n\n"
        for result in results[:10]:  # Limit to 10 results
            status_emoji = "✅" if result['status'] == 'sent' else "❌"
            search_text += f"{status_emoji} {result['sent_at'][:16]}\n"
            search_text += f"   👤 {result['full_name']}\n"
            search_text += f"   📧 {result['email']}\n"
            search_text += f"   📱 {result['phone']}\n\n"

        await message.answer(search_text[:4000])

    except Exception as e:
        await message.answer(f"❌ Ошибка поиска: {str(e)[:100]}")

@router.message(lambda message: message.text and message.text.startswith('/resend '))
async def resend_command(message: types.Message):
    """Resend email"""
    from database import Database
    from services import SMTPService

    config = Config()
    if message.from_user.id != config.admin_id:
        return

    try:
        email_query = message.text[8:].strip()  # Remove '/resend '
        if not email_query:
            await message.answer("Использование: /resend email@example.com")
            return

        db = Database(config.database_path)
        await db.init_db()
        results = await db.search_by_email(email_query)

        if not results:
            await message.answer(f"📧 Заявки с email '{email_query}' не найдены.")
            return

        # Use the most recent record
        record = results[0]

        smtp_service = SMTPService(
            config.smtp_server,
            config.smtp_port,
            config.smtp_user,
            config.smtp_password,
            config.smtp_from_email
        )

        # Resend email
        email_success = await smtp_service.send_course_access_email(
            record['email'],
            record['full_name'],
            record['course_name'],
            config.email_template,
            config.email_subject
        )

        # Log resend attempt
        await db.log_email_sent(
            record['email'],
            record['full_name'],
            record['phone'],
            record['course_name'],
            message.from_user.id,
            'resent_success' if email_success else 'resent_failed'
        )

        if email_success:
            await message.answer(f"✅ Письмо успешно переотправлено на {record['email']}")
        else:
            await message.answer(f"❌ Ошибка при переотправке письма на {record['email']}")

    except Exception as e:
        await message.answer(f"❌ Ошибка переотправки: {str(e)[:100]}")