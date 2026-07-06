import asyncio
import logging
import sqlite3
from aiogram import Bot, Dispatcher
from handlers import router
from config import TOKEN

# Автоматичне створення та оновлення потрібних таблиць при старті
conn = sqlite3.connect("bot_database.db")
cursor = conn.cursor()

# Створюємо базові таблиці
cursor.execute("CREATE TABLE IF NOT EXISTS referrals (worker_id INTEGER, client_id INTEGER, client_username TEXT, PRIMARY KEY (worker_id, client_id))")
cursor.execute("CREATE TABLE IF NOT EXISTS favorites (user_id INTEGER, model_id INTEGER, PRIMARY KEY (user_id, model_id))")

# Створюємо таблицю моделей, якщо її немає
cursor.execute("""
    CREATE TABLE IF NOT EXISTS models (
        id INTEGER PRIMARY KEY, 
        name TEXT, 
        age TEXT, 
        height TEXT, 
        breast TEXT, 
        city TEXT, 
        price_1h TEXT, 
        price_3h TEXT, 
        price_night TEXT, 
        photo_1 TEXT, 
        photo_2 TEXT
    )
""")
# ГАРАНТІЯ: Автоматично додаємо всі стовпчики, яких не вистачає у старій базі
try:
    cursor.execute("ALTER TABLE models ADD COLUMN height TEXT")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("ALTER TABLE models ADD COLUMN breast TEXT")
except sqlite3.OperationalError:
    pass

# ДОДАЄМО СТОВПЧИКИ ПРАЙСІВ, ЯКИХ НЕ ВИСТАЧАЄ:
try:
    cursor.execute("ALTER TABLE models ADD COLUMN price_1h TEXT")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("ALTER TABLE models ADD COLUMN price_3h TEXT")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("ALTER TABLE models ADD COLUMN price_night TEXT")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("ALTER TABLE models ADD COLUMN photo_1 TEXT")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("ALTER TABLE models ADD COLUMN photo_2 TEXT")
except sqlite3.OperationalError:
    pass


conn.commit()
conn.close()

# Токен твого бота (взято актуальний з твого скриншоту)
TOKEN = "8869893214 :AAHm-aAwzNAcaQnLTJXgJtkMvtY-Ivk02oU"

async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    
    print("🚀 БОТ УСПІШНО ЗАПУЩЕНИЙ ТА ПРАЦЮЄ!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

