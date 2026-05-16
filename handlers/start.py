from aiogram import Router, F
from aiogram.types import Message

from config import ADMIN_ID
from handlers.admin import admin_panel
from handlers.user import start as user_start
from aiogram.fsm.context import FSMContext

router = Router()

@router.message(F.text == "/start")
async def start_router(message: Message, state: FSMContext):

    if message.from_user.id == ADMIN_ID:
        return await admin_panel(message)

    return await user_start(message, state)