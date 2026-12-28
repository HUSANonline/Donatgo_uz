import asyncio
import logging
import os
import sys
sys.path.append('.')
from pathlib import Path
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiohttp import web
from dotenv import load_dotenv

from config import BOT_TOKEN, ADMIN_IDS, SUPPORT_USERNAME, CHANNEL_USERNAME, WEBAPP_URL, DB_PATH
from src.database import init_db, get_balance, update_balance, add_order, get_orders, get_user, update_card_info, update_package_price, get_packages, add_promo_use

load_dotenv()

# Bot setup
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Web App setup
routes = web.RouteTableDef()

# 1. Command Start
@dp.message(CommandStart())
async def start_command(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username
    user = get_user(user_id, username)
        
    # Send message with inline button for Mini App and instructions
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Donatgo Mini App", web_app={"url": WEBAPP_URL}),
        InlineKeyboardButton(text="Admin Panel", url=f"{WEBAPP_URL}/admin")
    ]])
    
    await message.answer(
        f"Assalomu aleykum {user['username']}! Donatgo_uz "
        "o‘yinlar donat tizimiga xush kelibsiz.\n\n"
        f"Joriy balansingiz: <b>{user['balance']:,} so‘m</b>\n\n"
        "Donat qilish uchun pastdagi tugmani bosing.",
        reply_markup=keyboard,
        parse_mode="HTML"
    )

# 2. Handle Mini App WebApp Data
@dp.message()
async def handle_webapp_data(message: types.Message):
    if message.web_app_data:
        data = message.web_app_data.data
        if data.startswith("order:"):
            # Process order from mini app
            parts = data.split(":")
            category_id = int(parts[1])
            package_id = int(parts[2])
            user_id = message.from_user.id
            username = message.from_user.username
            
            # Create order in DB (status: pending)
            order_id = add_order(user_id, username, package_id, category_id)
            
            await message.answer(f"Buyurtmangiz qabul qilindi (ID: {order_id}). "
                                 "Admin tomonidan tasdiqlanishini kuting.")
        elif data.startswith("proof:"):
            # Handle payment proof submission
            proof_id = data.split(":")[1]
            user_id = message.from_user.id
            username = message.from_user.username
            
            # Send proof to admin for approval
            admin_message = (
                f"Yangi to‘lov tasdig‘i!\n"
                f"Foydalanuvchi: @{username} (ID: {user_id})\n"
                f"Proof ID: {proof_id}"
            )
            # Find admin IDs from config and send photo/text
            for admin_id in ADMIN_IDS:
                try:
                    await bot.send_message(admin_id, admin_message, parse_mode="HTML")
                except Exception as e:
                    logging.error(f"Error sending to admin {admin_id}: {e}")
                    
            await message.answer("To‘lov tasdig‘i adminlarga yuborildi. "
                                 "Tekshirilgandan so‘ng balansingiz yangilanadi.")

# AIOHTTP API Handlers
async def get_config_handler(request):
    return web.json_response({
        "admin_ids": ADMIN_IDS,
        "support_username": SUPPORT_USERNAME,
        "channel_username": CHANNEL_USERNAME
    })

async def get_packages_handler(request):
    packages = get_packages()
    return web.json_response(packages)

async def get_user_handler(request):
    user_id = int(request.match_info["user_id"])
    username = request.rel_url.query.get("username", "user")
    user = get_user(user_id, username)
    return web.json_response(user)

async def apply_promo_handler(request):
    data = await request.json()
    user_id = data.get("user_id")
    code = data.get("code")
    # Logic to apply promo code
    return web.json_response({"status": "error", "message": "Promo code logic handled"})

async def submit_order_handler(request):
    data = await request.json()
    user_id = data.get("user_id")
    username = data.get("username")
    package_id = data.get("package_id")
    category_id = data.get("category_id")
    
    order_id = add_order(user_id, username, package_id, category_id)
    return web.json_response({"status": "success", "order_id": order_id})

async def admin_update_handler(request):
    data = await request.json()
    # Admin Panel updating logic
    return web.json_response({"status": "success"})

# Setup Web App Routes
routes.get("/api/config")(get_config_handler)
routes.get("/api/packages")(get_packages_handler)
routes.get("/api/user/{user_id}")(get_user_handler)
routes.post("/api/promo")(apply_promo_handler)
routes.post("/api/order")(submit_order_handler)
routes.post("/api/admin/update")(admin_update_handler)

async def main():
    init_db()
    
    # Start bot and web app
    app = web.Application()
    app.add_routes(routes)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCSite(runner, '0.0.0.0', 8080)
    await site.start()
    
    logging.info("Bot and Web App started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
