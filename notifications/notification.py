import os
import requests
from dotenv import load_dotenv

load_dotenv("env.cfg")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(url, data=payload, timeout=10)
    response.raise_for_status()

    return response.json()

send_telegram_message("Price Watcher has started running. Check the database for details.")