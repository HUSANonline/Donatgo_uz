import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart

# Bot tokenini shu erga kiriting
BOT_TOKEN = "8661950429:AAHDaeqzU3KJMAdeiLYuvgX5_FUe48-Y010"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! Donatgo_Uz botiga xush kelibsiz.\n\n"
        "Shaxsiy balansingizni to‘ldirish va o‘yin valyutalarini xarid qilish uchun quyidagi tugmani bosing."
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main() 
