import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

# TOKEN va ADMIN ID o‘zgaruvchilari (Render'ga sozlamalardan qo‘shing)
BOT_TOKEN = os.getenv("BOT_TOKEN", "6661950429:AABHGanUJKiV_NdgL1Vuvg5_fU04B-yL9G0")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8999549526"))

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Asosiy menyu
def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Balansni to‘ldirish", callback_data="top_up")],
        [InlineKeyboardButton(text="💎 Valyuta xaridi", callback_data="buy_currency")]
    ])

# Admin tasdiqlash tugmalari
def admin_confirm_keyboard(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_{user_id}"),
            InlineKeyboardButton(text="ish", callback_data=f"reject_{user_id}")
        ]
    ])

# /start komandasi
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Donatgo‘z botiga xush kelibsiz. "
        "Hisobingiz balansini to‘ldirish va o‘yin valyutalarini xarid qilish uchun quyidagi tugmani bosing.",
        reply_markup=main_menu()
    )

# Foydalanuvchi tugmani bosganda
@dp.callback_query(F.data == "top_up")
async def handle_top_up(callback_query: CallbackQuery):
    await callback_query.answer()
    await callback_query.message.answer(
        "To‘lov chekini (skrinshot) yoki to‘lov summasi va ID ma’lumotlaringizni yuboring. Admin tezkorlik bilan tekshiradi."
    )

@dp.callback_query(F.data == "buy_currency")
async def handle_buy_currency(callback_query: CallbackQuery):
    await callback_query.answer()
    await callback_query.message.answer("Tanlangan xizmat buyurtmasi qabul qilindi.")

# Rasm yuborilganda admin uchun tasdiqlash
@dp.message(F.photo)
async def handle_payment_photo(message: types.Message):
    user = message.from_user
    photo_id = message.photo[-1].file_id
    
    caption = (
        f"Yangi to‘lov cheki keldi!\n\n"
        f"Foydalanuvchi: {user.full_name} (@{user.username} yoki {user.id})\n"
        f"ID: `user.id`"
    )
    
    await bot.send_photo(
        chat_id=ADMIN_ID,
        photo=photo_id,
        caption=caption,
        reply_markup=admin_confirm_keyboard(user.id)
    )
    await message.answer("To‘lov yuborildi. Tez orada tekshiriladi.")

# Matnli xabar kelganda admin uchun tasdiqlash
@dp.message(F.text & ~F.text.startswith("/"))
async def handle_payment_text(message: types.Message):
    user = message.from_user
    
    text = (
        f"Yangi to‘lov so‘rovi!\n\n"
        f"Foydalanuvchi: {user.full_name} (@{user.username} yoki {user.id})\n"
        f"ID: `{user.id}`\n"
        f"Xabar: {message.text}"
    )
    
    await bot.send_message(
        chat_id=ADMIN_ID,
        text=text,
        reply_markup=admin_confirm_keyboard(user.id)
    )
    await message.answer("So‘rovingiz admin tomonidan tasdiqlandi.")

# Admin tasdiqlaganida
@dp.callback_query(F.data.startswith("approve_"))
async def admin_approve_callback(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    await bot.send_message(chat_id=callback.from_user.id, text="Tasdiqlandi.")
    await bot.send_message(chat_id=user_id, text="Sizning so‘rovingiz admin tomonidan tasdiqlandi!")
    await callback.message.edit_reply_markup(reply_markup=None)

# Admin rad etganida
@dp.callback_query(F.data.startswith("reject_"))
async def admin_reject_callback(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    await bot.send_message(chat_id=callback.from_user.id, text="Rad etildi.")
    await bot.send_message(chat_id=user_id, text="Kechirasiz, to‘lovingiz tasdiqlanmadi va rad etildi.")
    await callback.message.edit_reply_markup(reply_markup=None)

# Render uchun oddiy HTTP server funksiyasi
async def handle(request):
    return web.Response(text="Bot is running")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', int(os.environ.get('PORT', 10000)))
    await site.start()

async def main():
    await start_web_server()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
