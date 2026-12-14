import os
from flask import Flask
from threading import Thread

app_web = Flask('')

@app_web.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(host='0.0.0.0', port=port)

Thread(target=run_web).start()

import asyncio
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

from pyrogram import Client, filters
import json

API_ID = 32596324
API_HASH = "13729c6ff8bde8ec207648cae6353a6a"
BOT_TOKEN = "9256743364:AAGe-ci8dAgLyjUjRgHca54Lr9pT4uuTUVU"
ADMIN_ID = 8353397313

app = Client(
    "vault_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

DB_FILE = "vault_db.json"

if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        vault = json.load(f)
else:
    vault = {}

def save_db():
    with open(DB_FILE, "w") as f:
        json.dump(vault, f)

@app.on_message(filters.command("start") & filters.user(ADMIN_ID))
async def start(client, message):
    await message.reply(
        "🔐 **Твой скрытый архив активирован**\n\n"
        "📥 Отправь мне видео, фото или файл — я его спрячу.\n"
        "📤 Напиши `/get` — я пришлю всё обратно.\n"
        "🗑 Напиши `/clear` — удалю все файлы.\n\n"
        f"📊 Сейчас в архиве: **{len(vault)}** файлов."
    )

@app.on_message(filters.command("get") & filters.user(ADMIN_ID))
async def get_files(client, message):
    if not vault:
        await message.reply("📭 Архив пуст.")
        return
    
    await message.reply(f"📦 Достаю из архива ({len(vault)} шт.)...")
    
    for file_id, file_type in vault.items():
        try:
            if file_type == "photo":
                await message.reply_photo(file_id)
            elif file_type == "video":
                await message.reply_video(file_id)
            elif file_type == "document":
                await message.reply_document(file_id)
        except Exception as e:
            print(f"Ошибка: {e}")

@app.on_message(filters.command("clear") & filters.user(ADMIN_ID))
async def clear_vault(client, message):
    global vault
    vault = {}
    save_db()
    await message.reply("🗑 **Архив полностью очищен!**")

@app.on_message(filters.photo & filters.user(ADMIN_ID))
async def save_photo(client, message):
    vault[message.photo.file_id] = "photo"
    save_db()
    await message.reply(f"✅ Фото спрятано. Всего: {len(vault)}")

@app.on_message(filters.video & filters.user(ADMIN_ID))
async def save_video(client, message):
    vault[message.video.file_id] = "video"
    save_db()
    await message.reply(f"✅ Видео спрятано. Всего: {len(vault)}")

@app.on_message(filters.document & filters.user(ADMIN_ID))
async def save_doc(client, message):
    vault[message.document.file_id] = "document"
    save_db()
    await message.reply(f"✅ Файл спрятан. Всего: {len(vault)}")

@app.on_message(~filters.user(ADMIN_ID))
async def ignore(client, message):
    await message.reply("⛔ Это личный архив. Доступ запрещён.")

print("Бот-архив успешно запущен!")
app.run()
