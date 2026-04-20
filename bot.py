import os
import logging
from yt_dlp import YoutubeDL
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8698449423:AAEOSLFGf9UIq9JOCs_zxWIfkiliHLtrTOM"

logging.basicConfig(level=logging.INFO)

# إعداد yt-dlp
ydl_opts_video = {
    'format': 'best',
    'outtmpl': 'downloads/%(title)s.%(ext)s',
    'noplaylist': True,
}

ydl_opts_audio = {
    'format': 'bestaudio/best',
    'outtmpl': 'downloads/%(title)s.%(ext)s',
    'noplaylist': True,
}

os.makedirs("downloads", exist_ok=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أرسل رابط فيديو 📥\n"
        "اكتب /audio لتحويله إلى صوت فقط 🎧"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    await update.message.reply_text("⏳ جاري التحميل...")

    try:
        with YoutubeDL(ydl_opts_video) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        await update.message.reply_video(video=open(file_path, 'rb'))
        os.remove(file_path)

    except Exception as e:
        await update.message.reply_text(f"❌ خطأ:\n{str(e)}")

async def audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أرسل الرابط الآن لتحميله كصوت 🎧")

    context.user_data["audio"] = True

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    if not context.user_data.get("audio"):
        return await handle_message(update, context)

    await update.message.reply_text("⏳ جاري تحميل الصوت...")

    try:
        with YoutubeDL(ydl_opts_audio) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        await update.message.reply_audio(audio=open(file_path, 'rb'))
        os.remove(file_path)
        context.user_data["audio"] = False

    except Exception as e:
        await update.message.reply_text(f"❌ خطأ:\n{str(e)}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("audio", audio))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_audio))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
