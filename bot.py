import os
import re
import html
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


def to_html(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"^#{1,6}\s*(.+)$", lambda m: "**" + m.group(1).replace("**", "") + "**", text, flags=re.M)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"^\s*[\*\-]\s+", "• ", text, flags=re.M)
    text = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"<i>\1</i>", text)
    text = re.sub(r"^-{3,}$", "──────", text, flags=re.M)
    return text


def split_text(text, limit=3500):
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut == -1:
            cut = limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    parts.append(text)
    return parts


async def send(update, text):
    for part in split_text(text):
        try:
            await update.message.reply_text(to_html(part), parse_mode="HTML")
        except Exception:
            await update.message.reply_text(part)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hai! Tanya saya apa-apa.")


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.chat_data.pop("chat", None)
    await update.message.reply_text("Okey, kita mula topik baru.")


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        chat = context.chat_data.get("chat")
        if chat is None:
            chat = client.aio.chats.create(model=MODEL)
            context.chat_data["chat"] = chat
        res = await chat.send_message(update.message.text)
        text = res.text or "Maaf, tiada jawapan."
    except Exception as e:
        print("Gemini error:", e)
        text = "Maaf, ada masalah. Cuba lagi sekejap."
    await send(update, text)


if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
    app.run_polling()
