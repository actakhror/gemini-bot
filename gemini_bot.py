import logging
import google.generativeai as genai
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ===================== SOZLAMALAR =====================
TELEGRAM_TOKEN = "YOUR_TELEGRAM_TOKEN_HERE"   # @BotFather dan
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"   # aistudio.google.com dan

# ===================== GEMINI SOZLASH =====================
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# ===================== LOGGING =====================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Har bir foydalanuvchi uchun suhbat tarixi
chat_sessions = {}

# ===================== /start =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_sessions[user.id] = model.start_chat(history=[])
    await update.message.reply_text(
        f"Salom, {user.first_name}! 👋\n\n"
        "Men sun'iy intellekt yordamchisiman 🤖\n"
        "Istalgan savolingizni bering!\n\n"
        "📌 Suhbatni qayta boshlash: /reset"
    )

# ===================== /reset =====================
async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_sessions[user.id] = model.start_chat(history=[])
    await update.message.reply_text("🔄 Suhbat qayta boshlandi!")

# ===================== XABAR =====================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_message = update.message.text

    # Yuklanmoqda... ko'rsatish
    await update.message.chat.send_action("typing")

    # Foydalanuvchi session yo'q bo'lsa yangi yarat
    if user.id not in chat_sessions:
        chat_sessions[user.id] = model.start_chat(history=[])

    try:
        chat = chat_sessions[user.id]
        response = chat.send_message(user_message)
        reply = response.text

        await update.message.reply_text(reply)

    except Exception as e:
        await update.message.reply_text(
            "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring yoki /reset bosing."
        )
        logging.error(f"Xato: {e}")

# ===================== ASOSIY =====================
def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
