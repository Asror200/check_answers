import asyncio

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from handlers.start import router as start_router
from handlers.admin import router as admin_router
from handlers.user import router as user_router

from database import init_db


async def main():

    await init_db()

    bot = Bot(BOT_TOKEN)

    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(user_router)
    dp.include_router(admin_router)

    print("BOT IS WORKING")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())