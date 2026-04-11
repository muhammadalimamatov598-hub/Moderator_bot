import re
import os
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

warnings = {}

bad_words = [
    "fuck", "shit", "bitch",
    "sokin", "s0kin", "s*kin",
    "idiot", "ahmoq","nodon",
    "Идиот","durak","дурак",
    "сволочь","подонок","Глупый",
    "Шушера","тварь","tvar",
    "iflos","pastkash","laqma",
    "telba","tentak"
]

bad_patterns = [
    r"s[o0]k[i1]n",
    r"f[u*]ck",
    r"sh[i1]t"
]

ads_patterns = [
    r"t\.me/",
    r"@\w+",
    r"obuna bo‘ling",
    r"pul ishlash",
    r"bonus",
    r"kurs sotaman"
]

async def is_admin(chat_id, user_id):
    member = await bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]

@dp.message_handler(content_types=types.ContentTypes.TEXT)
async def filter(message: types.Message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    text = message.text.lower()

    if await is_admin(chat_id, user_id):
        return

    for ad in ads_patterns:
        if re.search(ad, text):
            await message.delete()
            await message.answer("🚫 Reklama taqiqlangan!")
            return

    for word in bad_words:
        if word in text:
            await punish(message, user_id)
            return

    for pattern in bad_patterns:
        if re.search(pattern, text):
            await punish(message, user_id)
            return

async def punish(message, user_id):
    chat_id = message.chat.id
    await message.delete()

    warnings[user_id] = warnings.get(user_id, 0) + 1

    if warnings[user_id] >= 3:
        await bot.ban_chat_member(chat_id, user_id)
        await message.answer("⛔ 3 marta buzdi → BAN!")
    else:
        await message.answer(f"⚠️ Ogohlantirish: {warnings[user_id]}/3")

@dp.message_handler(content_types=types.ContentTypes.NEW_CHAT_MEMBERS)
async def new_member(message: types.Message):
    await message.answer("👋 Xush kelibsiz! Reklama va spam taqiqlangan.")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)