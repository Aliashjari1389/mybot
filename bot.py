from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import openai
import os
from flask import Flask
import threading

# وب‌سرور کوچیک برای اینکه Render ربات رو زنده نگه داره
app_web = Flask(__name__)


@app_web.route("/")
def home():
    return "Bot is running!"


def run_web():
    app_web.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))


# --- تنظیمات ---
TELEGRAM_TOKEN = "9201855956:AAF0loOIbfCf_ezRA2nXgZqNFlQ4m0LSPOI"
AVALAI_KEY = "aa-7m9wLJu4WKWRXnZtSw1oZoppKrrLw2XlIktZhCqXe0EZejnj"

openai.api_base = "https://api.avalai.ir/v1"
openai.api_key = AVALAI_KEY

chat_histories = {}


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    if user_id not in chat_histories:
        chat_histories[user_id] = [
            {
                "role": "system",
                "content": "تو یک دستیار دوستانه و صمیمی هستی. فارسی جواب بده.",
            }
        ]

    chat_histories[user_id].append({"role": "user", "content": user_text})
    if len(chat_histories[user_id]) > 11:
        chat_histories[user_id] = [chat_histories[user_id][0]] + chat_histories[
            user_id
        ][-10:]

    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini", messages=chat_histories[user_id]
        )
        bot_reply = resp.choices[0].message.content
        chat_histories[user_id].append({"role": "assistant", "content": bot_reply})
        await update.message.reply_text(bot_reply)
    except Exception as e:
        await update.message.reply_text(f"خطا: {str(e)}")


if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()

    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
    print("Bot is running...")
    application.run_polling(timeout=60)
