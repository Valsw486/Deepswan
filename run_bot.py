import asyncio
import requests
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

BOT_TOKEN = "7512698527:AAHFpdzGkx_ksdwzH7dXx-pUbdgAWIBmdMc"
DJANGO_API_URL = "http://127.0.0.1:8000/api"


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    print(f"Получен /start от пользователя {user.id}")

    user_data = {
        'telegram_id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name
    }

    try:
        response = requests.post(f"{DJANGO_API_URL}/register/", json=user_data, timeout=10)

        if response.status_code == 201:
            await update.message.reply_text("✅ Вы успешно зарегистрированы в системе Deepswan!")
        else:
            await update.message.reply_text("❌ Ошибка регистрации")

    except Exception as e:
        await update.message.reply_text("⚠️ Сервер временно недоступен")
        print(f"Ошибка: {e}")


async def main():
    print("🤖 Создаем приложение бота...")
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start_command))

    print("🚀 Запускаем бота...")
    await application.initialize()
    await application.start()
    await application.updater.start_polling()

    print("✅ Бот запущен и слушает сообщения!")
    print("💡 Отправьте /start в Telegram для теста")

    # Бесконечное ожидание
    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Остановка бота...")
