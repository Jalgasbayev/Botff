⁶import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)
import json
import os

TOKEN = "8714180608:AAFiKwNkGxVF3h1REnhSwXMEbOWARDIginA"
ADMIN_ID = 8568826078

CHANNEL_USERNAME = "@Valiant_Akkount_Savdo"

bot = Bot(TOKEN)
dp = Dispatcher()

user_data = {}
USERS_FILE = "users.json"

if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        users = json.load(f)

    if isinstance(users, list):
        users = {}
else:
    users = {}

def save_users():
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💎 Donat olish")],
        [KeyboardButton(text="📞 Admin")]
    ],
    resize_keyboard=True
)

donat_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💎105 Almaz")],
        [KeyboardButton(text="💎341 Almaz")],
        [KeyboardButton(text="💎572 Almaz")],
        [KeyboardButton(text="💳 Kunlik")],
        [KeyboardButton(text="💳 Haftalik")],
        [KeyboardButton(text="💳 Oylik")],
        [KeyboardButton(text="🏠 Bosh menyu")]
    ],
    resize_keyboard=True
)

confirm_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✅ Tasdiqlash")],
        [KeyboardButton(text="❌ Orqaga")]
    ],
    resize_keyboard=True
)

subscribe_menu = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📢 Kanalga obuna bo'lish",
                url="https://t.me/Valiant_Akkount_Savdo"
            )
        ],
        [
            InlineKeyboardButton(
                text="✅ Obunani tekshirish",
                callback_data="check_sub"
            )
        ]
    ]
)
async def check_sub(user_id):
    member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
    return member.status not in ["left", "kicked"]


@dp.message(Command("stats"))
async def stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    await message.answer(
        f"📊 Bot statistikasi\n\n"
        f"👥 Jami foydalanuvchilar: {len(users)} ta"
    )
@dp.message(Command("users"))
async def users_list(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Sizda ruxsat yo'q")
        return

    text = "👥 Foydalanuvchilar:\n\n"

    for user in users.values():
        text += f"👤 {user['name']}\n"
        text += f"🆔 {user['id']}\n\n"

    await message.answer(text)


@dp.message(Command("start"))
async def start(message: Message):
    users[str(message.from_user.id)] = {
        "name": message.from_user.full_name,
        "username": message.from_user.username,
        "id": message.from_user.id
    }

    save_users()

    if not await check_sub(message.from_user.id):
        await message.answer(
            "❌ Botdan foydalanish uchun avval kanalga obuna bo'ling.",
            reply_markup=subscribe_menu
        )
        return

    user_data[message.from_user.id] = {"step": None}

    await message.answer(
        "🎮 Free Fire Donat Bot\n\nXush kelibsiz!",
        reply_markup=menu
    )
@dp.callback_query(lambda c: c.data == "check_sub")
async def check_subscription(callback: CallbackQuery):
    if await check_sub(callback.from_user.id):
        user_data[callback.from_user.id] = {"step": None}

        await callback.message.edit_text(
            "✅ Obuna tasdiqlandi!"
        )

        await callback.message.answer(
            "🎮 Xush kelibsiz!",
            reply_markup=menu
        )
    else:
        await callback.answer(
            "❌ Siz hali kanalga obuna bo'lmagansiz!",
            show_alert=True
        )


packages = {
    "💎105 Almaz": "13 000 so'm",
    "💎341 Almaz": "36 999 so'm",
    "💎572 Almaz": "59 999 so'm",
    "💳 Kunlik": "8 999 so'm",
    "💳 Haftalik": "24 999 so'm",
    "💳 Oylik": "85 999 so'm"
}


@dp.message()
async def handler(message: Message):
    user_id = message.from_user.id
    text = message.text or ""

    # Majburiy obunani tekshirish
    if not await check_sub(user_id):
        await message.answer(
            "❌ Avval kanalga obuna bo'ling.",
            reply_markup=subscribe_menu
        )
        return

    if user_id not in user_data:
        user_data[user_id] = {"step": None}

    data = user_data[user_id]

    if text == "💎 Donat olish":
        await message.answer(
            "Kerakli paketni tanlang:",
            reply_markup=donat_menu
        )
        return

    if text == "🏠 Bosh menyu":
        await message.answer(
            "🏠 Bosh menyu",
            reply_markup=menu
        )
        return

    if text == "📞 Admin":
        await message.answer("@ValiantElite")
        return

    if text in packages:
        data["package"] = text
        data["price"] = packages[text]

        await message.answer(
            f"📦 {text}\n"
            f"💰 {packages[text]}\n\n"
            "Buyurtmani tasdiqlaysizmi?",
            reply_markup=confirm_menu
        )
        return

    if text == "❌ Orqaga":
        await message.answer(
            "Kerakli paketni tanlang:",
            reply_markup=donat_menu
        )
        return

    if text == "✅ Tasdiqlash":
        data["step"] = "id"

        await message.answer(
            "💳 To'lov kartasi:\n\n"
            "KARTA RAQAMI\n"
            "👤 A/J\n\n"
            "To'lov qilgach Free Fire ID yuboring:"
        )
        return

    if data.get("step") == "id":
        data["game_id"] = text
        data["step"] = "nick"

        await message.answer("👤 Nick yuboring:")
        return

    if data.get("step") == "nick":
        data["nick"] = text
        data["step"] = "receipt"

        await message.answer("📸 Endi chek rasmini yuboring:")
        return

    if data.get("step") == "receipt":

        if not message.photo:
            await message.answer("❌ Iltimos, chek rasmini yuboring.")
            return

        caption = (
            "🆕 YANGI BUYURTMA\n\n"
            f"📦 Paket: {data['package']}\n"
            f"💰 Narx: {data['price']}\n\n"
            f"🆔 ID: {data['game_id']}\n"
            f"👤 Nick: {data['nick']}\n"
            f"👤 Username: @{message.from_user.username}\n"
            f"🆔 Telegram ID: {message.from_user.id}"
        )

        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=message.photo[-1].file_id,
            caption=caption
        )

        await message.answer(
            "✅ Buyurtmangiz muvaffaqiyatli qabul qilindi!\n\n"
            "⏳ Tez orada admin tomonidan ko'rib chiqiladi.",
            reply_markup=menu
        )

        user_data[user_id] = {"step": None}


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
  
