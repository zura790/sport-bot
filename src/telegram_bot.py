import os
import asyncio
import logging
from uuid import uuid4

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters
)

from src.dialogue import Dialogue
from src.knowledge import load_knowledge
from src.logger import add_event


load_dotenv()

logging.getLogger("httpx").setLevel(logging.CRITICAL)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_ID = os.getenv("TELEGRAM_ALLOWED_USER_ID", "")

knowledge = load_knowledge()


def allowed(update):
    return (
        update.effective_chat.type == "private"
        and str(update.effective_user.id) == ALLOWED_ID
    )


async def start(update, context):
    if not ALLOWED_ID:
        await update.message.reply_text(
            f"Ваш Telegram ID: {update.effective_user.id}\n"
            "Требуется настройка тестового доступа."
        )
        return

    if not allowed(update):
        await update.message.reply_text(
            "Бот работает в закрытом тестовом режиме."
        )
        return

    context.user_data["dialogue"] = Dialogue()

    await update.message.reply_text(
        "Привет! Я МГТУ Sport AI.\n\n"
        "Помогу узнать расписание тренировок, "
        "найти информацию о спортклубе, "
        "создать учебную заявку или жалобу.\n\n"
        "Используйте только тестовые данные.\n"
        "Выберите раздел или напишите свой вопрос.",
        reply_markup=ReplyKeyboardMarkup(
            [
                ["Расписание тренировок", "Спортивные секции"],
                ["Записаться на тренировку", "Подать жалобу"],
                ["Помощь"]
            ],
            resize_keyboard=True,
            is_persistent=True
        )
    )


async def respond(update, context):
    if not allowed(update):
        await update.message.reply_text(
            "Доступ ограничен."
        )
        return

    message = update.message.text

    hints = {
        "Расписание тренировок":
            "Укажите интересующий вид спорта.",
        "Записаться на тренировку":
            "Напишите: Хочу записаться на баскетбол.",
        "Подать жалобу":
            "Опишите ситуацию без персональных данных.",
        "Помощь":
            "Я помогу узнать расписание, создать учебную заявку или жалобу."
    }

    if message in hints:
        context.user_data["dialogue"] = Dialogue()
        await update.message.reply_text(hints[message])
        return

    if message == "Спортивные секции":
        context.user_data["dialogue"] = Dialogue()
        message = "Какие спортивные секции есть?"


    if len(message) > 4000:
        await update.message.reply_text(
            "Сообщение слишком длинное."
        )
        return

    dialogue = context.user_data.setdefault(
        "dialogue", Dialogue()
    )

    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING
    )

    try:
        answer, category, action = await asyncio.to_thread(
            dialogue.handle, message, knowledge
        )

        add_event(category, action, str(uuid4()))

    except Exception as error:
        print("Ошибка обработки:", type(error).__name__)
        await update.message.reply_text(
            "Возникла техническая ошибка. "
            "Попробуйте повторить запрос."
        )
        return

    for offset in range(0, len(answer), 3500):
        await update.message.reply_text(
            answer[offset:offset + 3500]
        )


def main():
    if not TOKEN:
        print("Токен не найден в файле .env")
        return

    application = Application.builder().token(TOKEN).build()

    application.add_handler(
        CommandHandler(
            "start", start,
            filters=filters.ChatType.PRIVATE
        )
    )

    application.add_handler(
        MessageHandler(
            filters.ChatType.PRIVATE
            & filters.TEXT
            & ~filters.COMMAND
            & filters.UpdateType.MESSAGE,
            respond
        )
    )

    print("Telegram-бот запускается...")
    print("Для остановки нажмите Control + C")

    try:
        application.run_polling(
            allowed_updates=["message"],
            drop_pending_updates=True
        )
    except Exception as error:
        print("Ошибка запуска:", type(error).__name__)


if __name__ == "__main__":
    main()
