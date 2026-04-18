import os
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from handlers import router
from database import connect_db

load_dotenv()

async def main():
    # Connect to db
    await connect_db()
    
    bot = Bot(token=os.getenv('BOT_TOKEN'))
    dp = Dispatcher()
    
    dp.include_router(router)
    
    print("[OK] Telegram Bot started in Python!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
