import requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "7879492871:AAGzPv4N5j9pll23LwQ5Pn-w5nrMsb7TKww"

# Only TTS API URL
TTS_API_URL = "https://ttsv2.fastdevelopers.workers.dev/tts"

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Spanish": "es",
    "French": "fr"
}

user_lang = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[lang] for lang in LANGUAGES.keys()]
    await update.message.reply_text(
        "Choose language:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.message.from_user.id

    if text in LANGUAGES:
        user_lang[user_id] = LANGUAGES[text]
        await update.message.reply_text(f"Language set to {text}\nNow send text 🎤")
        return

    if user_id not in user_lang:
        await update.message.reply_text("Please select a language first using /start")
        return

    lang = user_lang[user_id]

    try:
        response = requests.post(
            TTS_API_URL,
            json={
                "text": text,
                "lang": lang
            }
        )

        if response.status_code != 200:
            await update.message.reply_text(f"TTS API error: {response.status_code}")
            return

        with open("voice.mp3", "wb") as f:
            f.write(response.content)

        with open("voice.mp3", "rb") as audio:
            await update.message.reply_audio(audio=audio)

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

print("Bot running...")
app.run_polling()
