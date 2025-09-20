import requests
import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, token, api_url):
        self.token = token
        self.api_url = api_url
        self.application = Application.builder().token(token).build()

        # Регистрируем обработчики команд
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("info", self.info_command))

        # Регистрируем обработчик текстовых сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        logger.info(f"Получена команда /start от пользователя {user.id}")

        user_data = {
            'telegram_id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name
        }

        try:
            response = requests.post(
                f"{self.api_url}/register/",
                json=user_data,
                timeout=10
            )

            if response.status_code == 201:
                welcome_text = (
                    "✅ Вы успешно зарегистрированы в системе Deepswan!\n\n"
                    "Доступные команды:\n"
                    "/help - показать справку\n"
                    "/info - информация о вашем аккаунте\n"
                    "/start - перерегистрация"
                )
                await update.message.reply_text(welcome_text)
            elif response.status_code == 400:
                await update.message.reply_text("ℹ️ Вы уже зарегистрированы в системе!")
            else:
                logger.error(f"Ошибка регистрации: {response.status_code}, {response.text}")
                await update.message.reply_text("❌ Ошибка регистрации. Попробуйте позже.")

        except requests.exceptions.ConnectionError:
            logger.error("Сервер Django недоступен")
            await update.message.reply_text("⚠️ Сервер временно недоступен. Попробуйте позже.")
        except Exception as e:
            logger.error(f"Ошибка при регистрации: {e}")
            await update.message.reply_text("❌ Произошла ошибка при регистрации.")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка обычных текстовых сообщений"""
        user = update.effective_user
        text = update.message.text

        try:
            response = requests.post(
                f"{self.api_url}/message/",
                json={
                    'telegram_id': user.id,
                    'text': text
                },
                timeout=5
            )

            if response.status_code == 200:
                data = response.json()
                await update.message.reply_text(data['response_text'])
            else:
                await update.message.reply_text("❌ Ошибка обработки сообщения")

        except Exception as e:
            await update.message.reply_text("⚠️ Сервер временно недоступен")

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "🤖 Deepswan Bot - Справка\n\n"
            "Доступные команды:\n"
            "/start - регистрация в системе\n"
            "/help - показать эту справку\n"
            "/info - информация о вашем аккаунте\n\n"
            "Также вы можете просто отправлять сообщения боту, и они будут сохраняться!"
        )
        await update.message.reply_text(help_text)

    async def info_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user

        try:
            # Получаем информацию о пользователе из API
            response = requests.get(
                f"{self.api_url}/users/{user.id}/",
                timeout=5
            )

            if response.status_code == 200:
                user_data = response.json()
                info_text = (
                    "📋 Информация о вашем аккаунте:\n\n"
                    f"ID: {user_data['telegram_id']}\n"
                    f"Имя: {user_data['first_name']}\n"
                    f"Username: @{user_data['username']}\n"
                )
                await update.message.reply_text(info_text)
            else:
                await update.message.reply_text("❌ Аккаунт не найден. Используйте /start")

        except Exception:
            await update.message.reply_text("ℹ️ Ваш Telegram аккаунт:\n\n"
                                            f"ID: {user.id}\n"
                                            f"Имя: {user.first_name}\n"
                                            f"Username: @{user.username}")

    async def run(self):
        """Запуск бота"""
        logger.info("Запуск Telegram бота...")

        try:
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()

            logger.info("Бот успешно запущен и слушает сообщения!")
            print("=" * 50)
            print("🤖 Бот Deepswan запущен!")
            print("💡 Отправьте /start в Telegram")
            print("💡 Откройте http://localhost:8000/ для проверки API")
            print("💡 Админка: http://localhost:8000/admin/")
            print("=" * 50)

            # Бесконечный цикл
            while True:
                await asyncio.sleep(3600)  # Спим 1 час

        except Exception as e:
            logger.exception(f"Ошибка при запуске бота: {e}")
        finally:
            if self.application:
                await self.application.stop()
                await self.application.shutdown()


# Конфигурация
BOT_TOKEN = "7512698527:AAHFpdzGkx_ksdwzH7dXx-pUbdgAWIBmdMc"
DJANGO_API_URL = "http://127.0.0.1:8000/api"


async def main():
    bot = TelegramBot(BOT_TOKEN, DJANGO_API_URL)
    await bot.run()


if __name__ == "__main__":
    asyncio.run(main())