from pyrogram import Client, filters
from pytgcalls import PyTgCalls, idle
from pytgcalls.types.input_stream import AudioPiped
import yt_dlp
import asyncio
import os

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

app = Client("musicbot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
call = PyTgCalls(app)

async def get_audio_stream(query):
    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": True,
        "noplaylist": True,
        "default_search": "ytsearch1",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            info = info["entries"][0]
        return info["url"], info["title"]

@app.on_message(filters.command("play") & filters.group)
async def play(_, message):
    if len(message.command) < 2:
        return await message.reply_text("🎶 Kullanım: /play <şarkı adı>")
    query = " ".join(message.command[1:])
    await message.reply_text(f"🎧 '{query}' aranıyor...")
    stream_url, title = await get_audio_stream(query)
    chat_id = message.chat.id
    await call.join_group_call(chat_id, AudioPiped(stream_url))
    await message.reply_text(f"🎶 Şu anda çalıyor: **{title}** 💕")

@app.on_message(filters.command("stop") & filters.group)
async def stop(_, message):
    await call.leave_group_call(message.chat.id)
    await message.reply_text("🛑 Şarkı durduruldu aşkım!")

@call.on_stream_end()
async def on_stream_end(_, update):
    await call.leave_group_call(update.chat_id)

async def main():
    await app.start()
    await call.start()
    print("🎵 LunaMusicBot aktif bebeğim 💜")
    await idle()
    await app.stop()

if __name__ == "__main__":
    asyncio.run(main())
