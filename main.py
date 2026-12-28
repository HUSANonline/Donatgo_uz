import asyncio
import os
import http.server
import socketserver
import threading
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

BOT_TOKEN = os.getenv("BOT_TOKEN", "8661950429:AAHDaeqzU3KJMAdeiLYuvgX5_FUe48-Y010")
ADMIN_ID = int(
    os.getenv("ADMIN_ID", "8999549526")
)  # Replace with your Telegram numeric ID

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def main_menu() -> InlineKeyboardMarkup:
  return InlineKeyboardMarkup(
      inline_keyboard=[
          [
              InlineKeyboardButton(
                  text="💰 Balansni to'ldirish", callback_data="top_up"
              )
          ],
          [
              InlineKeyboardButton(
                  text="🎮 O'yin valyutasi xarid qilish",
                  callback_data="buy_currency",
              )
          ],
      ]
  )


def admin_confirm_keyboard(user_id: int) -> InlineKeyboardMarkup:
  return InlineKeyboardMarkup(
      inline_keyboard=[
          [
              InlineKeyboardButton(
                  text="✅ Tasdiqlash", callback_data=f"approve_{user_id}"
              ),
              InlineKeyboardButton(
                  text="❌ Rad etish", callback_data=f"reject_{user_id}"
              ),
          ]
      ]
  )


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
  await message.answer(
      (
          "Assalomu alaykum! Donatgo_Uz botiga xush kelibsiz.\n\n"
          "Shaxsiy balansingizni to'ldirish va o'yin valyutalarini xarid qilish"
          " uchun quyidagi tugmani bosing."
      ),
      reply_markup=main_menu(),
  )


@dp.callback_query(F.data == "top_up")
async def handle_top_up(callback: types.CallbackQuery):
  await callback.message.answer(
      "To'lov chekini (skrinshot) yoki to'lov summasi va ID ma'lumotlaringizni"
      " yuboring. Admin tekshirib tasdiqlaydi."
  )
  await callback.answer()


@dp.callback_query(F.data == "buy_currency")
async def handle_buy_currency(callback: types.CallbackQuery):
  await callback.message.answer(
      "Qaysi o'yin valyutasi kerakligini, miqdorini va o'yin ID raqamingizni"
      " yozib yuboring."
  )
  await callback.answer()


@dp.message(F.photo)
async def handle_payment_photo(message: types.Message):
  user = message.from_user
  caption = (
      f"🆕 Yangi to'lov so'rovi!\n"
      f"Foydalanuvchi: {user.full_name} (@{user.username or 'yoq'})\n"
      f"ID: {user.id}\n"
      f"Izoh: {message.caption or 'Yoq'}"
  )
  await bot.send_photo(
      chat_id=ADMIN_ID,
      photo=message.photo[-1].file_id,
      caption=caption,
      reply_markup=admin_confirm_keyboard(user.id),
  )
  await message.answer(
      "So'rovingiz adminga yuborildi. Tez orada tasdiqlanadi."
  )


@dp.message(F.text & ~F.text.startswith("/"))
async def handle_user_request(message: types.Message):
  user = message.from_user
  admin_text = (
      f"📩 Yangi so'rov!\n"
      f"Foydalanuvchi: {user.full_name} (@{user.username or 'yoq'})\n"
      f"ID: {user.id}\n"
      f"Xabar: {message.text}"
  )
  await bot.send_message(
      chat_id=ADMIN_ID,
      text=admin_text,
      reply_markup=admin_confirm_keyboard(user.id),
  )
  await message.answer(
      "Xabaringiz adminga yuborildi. Tasdiqlashini kuting."
  )


@dp.callback_query(F.data.startswith("approve_"))
async def admin_approve(callback: types.CallbackQuery):
  if callback.from_user.id != ADMIN_ID:
    await callback.answer("Siz admin emassiz!", show_alert=True)
    return
  user_id = int(callback.data.split("_")[1])
  await bot.send_message(
      user_id, "✅ Sizning so'rovingiz admin tomonidan tasdiqlandi!"
  )
  await callback.message.edit_reply_markup(reply_markup=None)
  await callback.message.answer(
      f"Foydalanuvchi {user_id} so'rovi tasdiqlandi."
  )
  await callback.answer("Tasdiqlandi")


@dp.callback_query(F.data.startswith("reject_"))
async def admin_reject(callback: types.CallbackQuery):
  if callback.from_user.id != ADMIN_ID:
    await callback.answer("Siz admin emassiz!", show_alert=True)
    return
  user_id = int(callback.data.split("_")[1])
  await bot.send_message(
      user_id, "❌ Kechirasiz, sizning so'rovingiz rad etildi."
  )
  await callback.message.edit_reply_markup(reply_markup=None)
  await callback.message.answer(f"Foydalanuvchi {user_id} so'rovi rad etildi.")
  await callback.answer("Rad etildi")


class HealthHandler(http.server.BaseHTTPRequestHandler):

  def do_GET(self):
    self.send_response(200)
    self.send_header("Content-type", "text/plain")
    self.end_headers()
    self.wfile.write(b"Bot is running")


def start_health_server():
  port = int(os.environ.get("PORT", 8080))
  with socketserver.TCPServer(("", port), HealthHandler) as httpd:
    httpd.serve_forever()


async def main():
  threading.Thread(target=start_health_server, daemon=True).start()
  await dp.start_polling(bot)


if __name__ == "__main__":
  asyncio.run(main())
