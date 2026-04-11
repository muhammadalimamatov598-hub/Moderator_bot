import re
import logging
import os
import time
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

# 🔐 TOKEN (Railway ENV dan olinadi)
TOKEN = os.getenv("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

logging.basicConfig(level=logging.INFO)

warnings = {}
user_last_message = {}

# 🤬 so‘kinishlar
bad_words = [
    "fuck", "shit", "bitch",
    "sokin", "s0kin", "s*kin",
    "idiot", "ahmoq", "nodon",
    "durak", "дурак",
    "сволочь", "подонок",
    "iflos", "pastkash", "laqma",
    "telba", "tentak"
]

# 🧠 regex (yashirin)
bad_patterns = [
    r"s[o0]k[i1]n",
    r"f[u*]ck",
    r"sh[i1]t"
]

# 🚫 reklama
ads_patterns = [
    r"t\.me/",
    r"@\w+",
    r"http[s]?://",
    r"obuna",
    r"bonus",
    r"pul ishlash",
    r"kurs sotaman"
]

# 👑 admin tekshiruv
async def is_admin(chat_id, user_id):
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        return member.status in ["administrator", "creator"]
    except:
        return False

# ⚡ FLOOD (spam) tekshiruv
def is_flood(user_id):
    now = time.time()
    last = user_last_message.get(user_id, 0)

    user_last_message[user_id] = now

    # 2 soniyadan tez yozsa
    return now - last < 2

# ⚠️ JAZO
async def punish(message, user_id):
    chat_id = message.chat.id

    try:
        await message.delete()
    except:
        pass

    warnings[user_id] = warnings.get(user_id, 0) + 1

    if warnings[user_id] >= 3:
        await bot.ban_chat_member(chat_id, user_id)
        await message.answer("⛔ 3 marta buzdi → BAN!")
    else:
        await message.answer(f"⚠️ Ogohlantirish: {warnings[user_id]}/3")

# 🧹 FILTER
@dp.message_handler(content_types=types.ContentTypes.TEXT)
async def filter(message: types.Message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    text = message.text.lower()

    if await is_admin(chat_id, user_id):
        return

    # ⚡ FLOOD
    if is_flood(user_id):
        await punish(message, user_id)
        return

    # 🚫 REKLAMA
    for ad in ads_patterns:
        if re.search(ad, text):
            await punish(message, user_id)
            return

    # 🤬 SO‘KINISH (oddiy)
    for word in bad_words:
        if word in text:
            await punish(message, user_id)
            return

    # 🤬 SO‘KINISH (regex)
    for pattern in bad_patterns:
        if re.search(pattern, text):
            await punish(message, user_id)
            return

# 👋 yangi user
@dp.message_handler(content_types=types.ContentTypes.NEW_CHAT_MEMBERS)
async def new_member(message: types.Message):
    await message.answer("👋 Xush kelibsiz!\n🚫 Reklama va spam taqiqlangan.")

# ❗ ERROR HANDLER (bot yiqilib ketmasligi uchun)
@dp.errors_handler()
async def errors_handler(update, exception):
    logging.error(f"Xato: {exception}")
    return True

# ▶️ START
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)