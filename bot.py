import re  
  import os  
  from aiogram import Bot, Dispatcher, types  
  from aiogram.utils import executor  
    
  TOKEN = os.getenv("8770903275:AAFAI_BvWkvdvlZTdod8vsv6UQzfXoksG8k")  
    
  bot = Bot(token=TOKEN)  
  dp = Dispatcher(bot)  
  warnings = {}  
    
  # 🤬 katta so‘kinish listi (namuna)  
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
    
  # 🧠 regex (yashirin yozilish)  
  bad_patterns = [  
      r"s[o0]k[i1]n",  
      r"f[u*]ck",  
      r"sh[i1]t"  
  ]  
    
  # 🚫 reklama pattern  
  ads_patterns = [  
      r"t\.me/",  
      r"@\w+",  
      r"obuna bo‘ling",  
      r"pul ishlash",  
      r"bonus",  
      r"kurs sotaman"  
  ]  
    
  # 👑 admin tekshiruv  
  async def is_admin(chat_id, user_id):  
      member = await bot.get_chat_member(chat_id, user_id)  
      return member.status in ["administrator", "creator"]  
    
  # 🧹 FILTER  
  @dp.message_handler(content_types=types.ContentTypes.TEXT)  
  async def filter(message: types.Message):  
      user_id = message.from_user.id  
      chat_id = message.chat.id  
      text = message.text.lower()  
    
      if await is_admin(chat_id, user_id):  
          return  
    
      # 🚫 REKLAMA  
      for ad in ads_patterns:  
          if re.search(ad, text):  
              await message.delete()  
              await message.answer("🚫 Reklama taqiqlangan!")  
              return  
    
      # 🤬 SO‘KINISH (list)  
      for word in bad_words:  
          if word in text:  
              await punish(message, user_id)  
              return  
    
      # 🤬 SO‘KINISH (regex)  
      for pattern in bad_patterns:  
          if re.search(pattern, text):  
              await punish(message, user_id)  
              return  
    
  # ⚠️ JAZO SISTEMASI  
  async def punish(message, user_id):  
      chat_id = message.chat.id  
      await message.delete()  
    
      warnings[user_id] = warnings.get(user_id, 0) + 1  
    
      if warnings[user_id] >= 3:  
          await bot.ban_chat_member(chat_id, user_id)  
          await message.answer("⛔ 3 marta buzdi → BAN!")  
      else:  
          await message.answer(f"⚠️ Ogohlantirish: {warnings[user_id]}/3")  
    
  # 👋 yangi user  
  @dp.message_handler(content_types=types.ContentTypes.NEW_CHAT_MEMBERS)  
  async def new_member(message: types.Message):  
      await message.answer("👋 Xush kelibsiz! Reklama va spam taqiqlangan.")  
    
  if __name__ == "__main__":  
      executor.start_polling(dp, skip_updates=True)