import os
import requests

# Hardcoded Telegram credentials
BOT_TOKEN = "YOUR_TELEGRAM_API_KEY_HERE" # Paste token from BotFather (e.g. "123456789:ABCdef...")
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID_HERE"   # Paste numeric chat ID (e.g. "987654321")

def send_telegram_alert(message_content, image_path=None):
    """Sends an instant notification (text + optional image) to Telegram."""
    if image_path and os.path.exists(image_path):
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
        data = {
            "chat_id": CHAT_ID,
            "caption": message_content,
            "parse_mode": "Markdown",
        }
        try:
            with open(image_path, "rb") as image_file:
                files = {"photo": image_file}
                response = requests.post(url, data=data, files=files)
            if response.status_code == 200:
                print("✅ Telegram photo notification dispatched successfully!")
            else:
                print(f"⚠️ Telegram server responded with error: {response.text}")
        except Exception as e:
            print(f"❌ Connection error: {e}")
    else:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": CHAT_ID,
            "text": message_content,
            "parse_mode": "Markdown",
        }
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                print("✅ Telegram text notification dispatched successfully!")
            else:
                print(f"⚠️ Telegram server responded with error: {response.text}")
        except Exception as e:
            print(f"❌ Connection error: {e}")