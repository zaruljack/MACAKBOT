import os
from threading import Thread
from flask import Flask
from google import genai
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ["BOT_TOKEN"]
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

client = genai.Client()  # baca GEMINI_API_KEY automatik

web = Flask(__name__)

@web.route("/")
def home():
    return "Bot is running"

def run_web():
    web.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hai! Tanya saya apa-apa.")

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        res = await client.aio.models.generate_content(
            model=MODEL,
            contents=update.message.text,
        )
        text = res.text or "Maaf, tiada jawapan."
    except Exception as e:
        print("Gemini error:", e)
        text = "Maaf, ada masalah. Cuba lagi sekejap."
    await update.message.reply_text(text[:4000])

if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
    app.run_polling()
