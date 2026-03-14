import os
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pytgcalls import GroupCallFactory
from yt_dlp import YoutubeDL

API_ID = 30772613
API_HASH = "cab6f38a03c5f223ffd6b22f279a9ea3"
BOT_TOKEN = "7548642208:AAHWwM_D2ms5okGUuPhVRey1haviT5fIwJc"

app = Client("music_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
group_call_factory = GroupCallFactory(app)
calls = {}

ytdl_options = {
    "format": "bestaudio/best",
    "geo_bypass": True,
    "nocheckcertificate": True,
    "no_warnings": True,
    "quiet": True,
    "outtmpl": "downloads/%(id)s.%(ext)s",
}

async def get_group_call(chat_id):
    if chat_id not in calls:
        calls[chat_id] = group_call_factory.get_file_group_call()
    return calls[chat_id]

@app.on_message(filters.command("start"))
async def start_command(client, message: Message):
    await message.reply_text("مرحباً! أنا بوت تشغيل الموسيقى والفيديو. أرسل لي رابط يوتيوب لتشغيل الموسيقى أو الفيديو في المكالمة الصوتية.")

@app.on_message(filters.command("play"))
async def play_command(client, message: Message):
    chat_id = message.chat.id
    if not message.reply_to_message and len(message.command) < 2:
        await message.reply_text("الرجاء إرسال رابط يوتيوب أو الرد على رسالة تحتوي على رابط.")
        return

    url = message.reply_to_message.text if message.reply_to_message and message.reply_to_message.text else message.command[1]
    
    if "youtube.com" not in url and "youtu.be" not in url:
        await message.reply_text("الرجاء إرسال رابط يوتيوب صالح.")
        return

    await message.reply_text(f"جاري معالجة الرابط...")

    try:
        with YoutubeDL(ytdl_options) as ytdl:
            info = ytdl.extract_info(url, download=False)
            title = info.get("title", "غير معروف")
            
            os.makedirs("downloads", exist_ok=True)
            ytdl.download([url])
            file_path = ytdl.prepare_filename(info)

        group_call = await get_group_call(chat_id)
        
        if not group_call.is_connected:
            await group_call.join(chat_id)
        
        await group_call.start_audio(file_path)
        await message.reply_text(f"بدء تشغيل: {title}")

    except Exception as e:
        await message.reply_text(f"حدث خطأ: {e}")

@app.on_message(filters.command("stop"))
async def stop_command(client, message: Message):
    chat_id = message.chat.id
    if chat_id in calls:
        group_call = calls[chat_id]
        await group_call.stop()
        await message.reply_text("تم إيقاف التشغيل.")
    else:
        await message.reply_text("لا يوجد شيء قيد التشغيل.")

print("Bot starting...")
app.run()
