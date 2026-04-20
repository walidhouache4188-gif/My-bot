import os
import logging
from yt_dlp import YoutubeDL
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ.get("8698449423:AAEOSLFGf9UIq9JOCs_zxWIfkiliHLtrTOM")

logging.basicConfig(level=logging.INFO)

os.makedirs("downloads", exist_ok=True)

ydl_video = {
    'format': 'best',
    'outtmpl': 'downloads/%(title)s.%(ext)s',
    'noplaylist': True,
}

ydl_audio = {
    'format': 'bestaudio/best',
    'outtmpl': 'downloads/%(title)s.%(ext)s',
    'noplaylist': True,
}

USER_MODE = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أرسل رابط فيديو 📥\nأو اكتب /audio لتحميل صوت فقط 🎧"
    )

async def audio_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    USER_MODE[update.effective_user.id] = "audio"
    await update.message.reply_text("أرسل الرابط الآن 🎧")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    user_id = update.effective_user.id
    mode = USER_MODE.get(user_id, "video")

    await update.message.reply_text("⏳ جاري التحميل...")

    try:
        ydl_opts = ydl_audio if mode == "audio" else ydl_video

        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        with open(file_path, 'rb') as f:
            if mode == "audio":
                await update.message.reply_audio(audio=f)
            else:
                await update.message.reply_video(video=f)

        os.remove(file_path)
        USER_MODE[user_id] = "video"

    except Exception as e:
        await update.message.reply_text(f"❌ خطأ:\n{e}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("audio", audio_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
