import os
import random
import sqlite3
from datetime import time
from contextlib import closing

import gspread
from google.oauth2.service_account import Credentials
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackContext
)

# -------------------- Конфиг --------------------
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
# TOKEN = "8049720367:AAEzCt12NJIeHmtY8E92Jl7qYTIc3sWcAqo"
TZ_NAME = os.getenv("TZ", "Asia/Yerevan")
TZ = timezone(TZ_NAME)

DEFAULT_HOUR = int(os.getenv("DEFAULT_HOUR", "9"))
DEFAULT_MINUTE = int(os.getenv("DEFAULT_MINUTE", "0"))

DB_PATH = "subscribers.sqlite3"

# Google Sheets конфигурация
GOOGLE_SHEETS_URL = "https://docs.google.com/spreadsheets/d/1r0T8ACW2U1eRR4O2iNq7XXGDOS-6pnPgIrp6Ol-J7yc/edit?usp=sharing"
SHEET_NAME = "MESSAGES"
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

# -------------------- Google Sheets функции --------------------
def get_messages_from_sheets():
    """
    Получает сообщения из Google Sheets с листа MESSAGES
    """
    try:
        # Настройка аутентификации
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        
        # Проверяем наличие файла с учетными данными
        if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
            print(f"Файл {GOOGLE_CREDENTIALS_FILE} не найден. Используем fallback сообщения.")
            return get_fallback_messages()
        
        credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_FILE, scopes=scope)
        gc = gspread.authorize(credentials)
        
        # Открываем таблицу по URL
        spreadsheet = gc.open_by_url(GOOGLE_SHEETS_URL)
        
        # Получаем лист MESSAGES
        worksheet = spreadsheet.worksheet(SHEET_NAME)
        
        # Получаем все значения из колонки A (первая колонка)
        all_values = worksheet.col_values(1)
        
        # Фильтруем пустые строки и заголовки
        messages = [msg.strip() for msg in all_values if msg.strip() and msg.strip() != "MESSAGES"]
        
        if messages:
            print(f"Получено {len(messages)} сообщений из Google Sheets")
            return messages
        else:
            print("Не удалось получить сообщения из Google Sheets. Используем fallback.")
            return get_fallback_messages()
            
    except Exception as e:
        print(f"Ошибка при получении сообщений из Google Sheets: {e}")
        print("Используем fallback сообщения.")
        return get_fallback_messages()

def get_fallback_messages():
    """
    Возвращает fallback сообщения, если не удается получить из Google Sheets
    """
    return [
        "Что на ужин?",
        "Купила хлеб?",
        "Забрать молоко по пути?",
        "Есть кофе дома?",
        "У нас осталась гречка?",
        "Что приготовить вечером?",
        "Ты заказала воду?",
        "Нужно яйца купить?",
        "Я возьму мясо, или не надо?",
        "Хочешь пиццу сегодня?",
        "Ты дома?",
        "Когда закончишь?",
        "Успеешь к 7?",
        "Долго ещё?",
        "Я еду, скоро буду.",
        "Ты свободна поговорить?",
        "У тебя совещание сейчас?",
        "Когда освободишься?",
        "Могу за тобой заехать.",
        "Далеко?",
        "Ты поела?",
        "Тепло оделась?",
        "Как самочувствие?",
        "Не устала?",
        "Пей воду.",
        "Отдохни чуть-чуть.",
        "Как ты там?",
        "Всё нормально?",
        "Лекарство выпила?",
        "Я скучаю.",
        "Люблю тебя ❤️",
        "Ты у меня лучшая.",
        "Скучаю по тебе.",
        "Думаю о тебе.",
        "Ты моя радость.",
        "Хочу скорее домой к тебе.",
        "Обнимаю мысленно.",
        "Ты мой космос.",
        "Спасибо, что ты есть.",
        "Засыпай спокойно, я рядом.",
        "Я съел все конфеты 😅",
        "Наш пёс думает, что я странный.",
        "Я герой — помыл посуду!",
        "Кот опять на столе.",
        "Я в пробке, как будто в тюрьме.",
        "Я к тебе с пиццей и цветами!",
        "Угадай, кто забыл ключи? 🙈",
        "Я шеф-повар макарон.",
        "Купил твой любимый шоколад.",
        "Ты – мой Wi-Fi, без тебя нет связи.",
        "Пойдём в кино вечером?",
        "Может, прогуляемся?",
        "Ты хочешь в ресторан?",
        "Поедем в выходные за город?",
        "Что делаем завтра?",
        "Хочешь заказать суши?",
        "Я забронировал столик.",
        "Пойдём к друзьям?",
        "Как насчёт сериала вечером?",
        "Может, в парк после работы?",
        "Ты справишься!",
        "Всё получится.",
        "Не переживай.",
        "Я с тобой.",
        "Горд за тебя.",
        "Ты молодец.",
        "Верю в тебя.",
        "Всё будет хорошо.",
        "Не волнуйся, решим.",
        "Я рядом.",
        "Где мои носки?",
        "Я забыл зонт.",
        "Ты закрыла дверь?",
        "Я не помню, выключил плиту.",
        "Ты взяла ключи?",
        "Машина на парковке?",
        "Встретимся у метро?",
        "Я задержусь.",
        "Звони, если что.",
        "Жду тебя.",
        "Доброе утро ☀️",
        "Как спала?",
        "Проснулась?",
        "Я на работе уже.",
        "Тебе кофе в постель?",
        "Спокойной ночи 🌙",
        "Сладких снов.",
        "Засыпай скорее.",
        "Я укрою тебя одеялом.",
        "Соня, вставай 😁",
        "Ты моя принцесса.",
        "Скучаю без твоих шуток.",
        "Хочу твой борщ.",
        "Ты мой заряд энергии.",
        "Я без тебя — как без воздуха.",
        "Улыбнись!",
        "Ты мне снилась.",
        "Считаю минуты до встречи.",
        "Ты – моё счастье.",
        "Обнимаю крепко 🤗",
    ]

# -------------------- Сообщения --------------------
# Инициализируем сообщения из Google Sheets
MESSAGES = get_messages_from_sheets()

# -------------------- Хранилище --------------------
DDL = """
CREATE TABLE IF NOT EXISTS subscribers(
  chat_id INTEGER PRIMARY KEY,
  hour INTEGER NOT NULL,
  minute INTEGER NOT NULL
);
"""

def db():
    return sqlite3.connect(DB_PATH)

def init_db():
    with closing(db()) as conn:
        conn.execute(DDL)
        conn.commit()

def upsert_sub(chat_id: int, hour: int, minute: int):
    with closing(db()) as conn:
        conn.execute(
            "INSERT INTO subscribers(chat_id,hour,minute) VALUES(?,?,?) "
            "ON CONFLICT(chat_id) DO UPDATE SET hour=excluded.hour, minute=excluded.minute",
            (chat_id, hour, minute)
        )
        conn.commit()

def remove_sub(chat_id: int):
    with closing(db()) as conn:
        conn.execute("DELETE FROM subscribers WHERE chat_id=?", (chat_id,))
        conn.commit()

def get_sub(chat_id: int):
    with closing(db()) as conn:
        cur = conn.execute("SELECT hour, minute FROM subscribers WHERE chat_id=?", (chat_id,))
        row = cur.fetchone()
        return row if row else None

def all_subscribers():
    with closing(db()) as conn:
        return list(conn.execute("SELECT chat_id, hour, minute FROM subscribers"))

# -------------------- Планировщик --------------------
scheduler = AsyncIOScheduler(timezone=TZ)

async def on_startup(app: Application):
    # планируем задачи для всех уже подписанных
    schedule_jobs(app)
    # стартуем APScheduler, теперь уже есть running loop
    scheduler.start()

def schedule_jobs(app: Application):
    # чистим предыдущие задачи
    for job in scheduler.get_jobs():
        job.remove()

    # по одному daily-job на каждого подписчика
    for chat_id, hour, minute in all_subscribers():
        trigger = CronTrigger(hour=hour, minute=minute, timezone=TZ)
        scheduler.add_job(
            send_daily_message,
            trigger=trigger,
            args=[app, chat_id],
            id=f"chat-{chat_id}",
            replace_existing=True,
            misfire_grace_time=3600,  # если проспали — отправим в течение часа
        )

async def send_daily_message(app: Application, chat_id: int):
    text = random.choice(MESSAGES)
    try:
        await app.bot.send_message(chat_id=chat_id, text=text)
    except Exception as e:
        # В проде можно логировать
        print(f"Send error to {chat_id}: {e}")

# -------------------- Хэндлеры --------------------
async def start(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    # если пользователь указал время сразу: /start 08:30
    hour, minute = DEFAULT_HOUR, DEFAULT_MINUTE
    if context.args:
        try:
            hh, mm = context.args[0].split(":")
            hour, minute = int(hh), int(mm)
        except Exception:
            pass
    upsert_sub(chat_id, hour, minute)
    schedule_jobs(context.application)
    await update.message.reply_text(
        f"Подписал тебя на ежедневные сообщения в {hour:02d}:{minute:02d} ({TZ_NAME}).\n"
        f"Поменять время: /time HH:MM\nОстановить: /stop\nРазово сейчас: /sendnow"
    )

async def stop(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    remove_sub(chat_id)
    # перезапланируем задачи; если была задача — она уйдёт
    schedule_jobs(context.application)
    await update.message.reply_text("Ок, больше слать не буду. Вернуться: /start")

async def set_time(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    if not context.args:
        await update.message.reply_text("Укажи время: /time HH:MM (например, /time 09:30)")
        return
    try:
        hh, mm = context.args[0].split(":")
        hour, minute = int(hh), int(mm)
        assert 0 <= hour <= 23 and 0 <= minute <= 59
    except Exception:
        await update.message.reply_text("Неверный формат. Нужно HH:MM (24-часовой формат).")
        return
    upsert_sub(chat_id, hour, minute)
    schedule_jobs(context.application)
    await update.message.reply_text(f"Готово! Теперь буду писать в {hour:02d}:{minute:02d} ({TZ_NAME}).")

async def status(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    row = get_sub(chat_id)
    if row:
        hour, minute = row
        await update.message.reply_text(f"Ты подписан. Время: {hour:02d}:{minute:02d} ({TZ_NAME}).")
    else:
        await update.message.reply_text("Ты не подписан. Жми /start")

async def sendnow(update: Update, context: CallbackContext):
    await update.message.reply_text(random.choice(MESSAGES))

async def refresh_messages(update: Update, context: CallbackContext):
    """
    Обновляет сообщения из Google Sheets
    """
    global MESSAGES
    old_count = len(MESSAGES)
    MESSAGES = get_messages_from_sheets()
    new_count = len(MESSAGES)
    
    await update.message.reply_text(
        f"Сообщения обновлены! Было: {old_count}, стало: {new_count} сообщений.\n"
        f"Попробуй: /sendnow"
    )

# -------------------- Main --------------------
def main():
    init_db()

    app = Application.builder().token(TOKEN).post_init(on_startup).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("time", set_time))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("sendnow", sendnow))
    app.add_handler(CommandHandler("refresh", refresh_messages))

    print(f"Bot started. TZ={TZ_NAME}")
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()
