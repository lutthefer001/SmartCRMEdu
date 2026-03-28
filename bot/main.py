import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from datetime import datetime

# In a real app, you would import models and db from your app
# from app.models import db, Student, Attendance, Group

TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Bot logic for Parents and Students
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Assalomu alaykum! SmartCRM tizimiga xush kelibsiz.\n"
        "Siz bu yerda o'quv jarayoni va to'lovlar haqida ma'lumot olishingiz mumkin."
    )

@dp.message(Command("schedule"))
async def cmd_schedule(message: types.Message):
    # Mock schedule for a teacher
    schedule = (
        "📅 Bugungi darslaringiz:\n"
        "14:00 - Python Foundation (Xona 3)\n"
        "16:00 - Data Science (Xona 1)\n"
        "18:00 - Frontend (Xona 2)"
    )
    await message.answer(schedule)

# Logic to send notifications (called from Flask or internally)
async def send_absence_notification(student_name, parent_id):
    msg = f"❗ Diqqat! Talaba {student_name} bugungi darsga kelmadi. Iltimos, sababini ko'rsating."
    try:
        await bot.send_message(parent_id, msg)
    except Exception as e:
        print(f"Error sending absence notification: {e}")

async def send_payment_reminder(student_name, amount, due_date, parent_id):
    msg = f"💸 Eslatma: {student_name} uchun {due_date} sa'nasigacha {amount} UZS to'lov qilishingiz kutilmoqda."
    try:
        await bot.send_message(parent_id, msg)
    except Exception as e:
        print(f"Error sending payment reminder: {e}")

async def main():
    logging.basicConfig(level=logging.INFO)
    print("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
