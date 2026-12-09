import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("MACAKBOT hidup! Taip je apa kau nak masak, contoh: loaded potato 50 bijik")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    prompt = f"Kau adalah pembantu kedai loaded potato. User cakap: {user_text}. Kira total bahan yang diperlukan dalam kg/g dan bagi shopping list dalam Bahasa Melayu santai. Resepi asas loaded potato: kentang 350g, cheese 60g, beans 120g sebijik."
    try:
        res = model.generate_content(prompt)
        await update.message.reply_text(res.text)
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
app.run_polling()
