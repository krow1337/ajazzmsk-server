import asyncio
import websockets
import json
import aiohttp
from datetime import datetime
from flask import Flask
from flask_cors import CORS
import threading

app = Flask(__name__)
CORS(app)

connected_clients = set()

# Telegram настройки (ЗАМЕНИ НА СВОИ)
TELEGRAM_TOKEN = "8305631902:AAGnsDlJHsR4-BjpuvmzcB3gUO4n4fEfOM8"  # ТВОЙ ТОКЕН
TELEGRAM_CHAT_ID = "7661793351"  # ТВОЙ ID

async def send_to_telegram(from_number, text):
    message = f"📨 *Новая SMS*\n\n👤 *От:* {from_number}\n📝 *Текст:* {text}"
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    try:
        async with aiohttp.ClientSession() as session:
            await session.post(url, json=data)
    except Exception as e:
        print(f"Ошибка отправки в Telegram: {e}")

@app.route('/')
def index():
    return "AJAZZMSK Server Running"

async def handler(websocket):
    client_id = id(websocket)
    connected_clients.add(websocket)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 📱 Новый клиент #{client_id}")
    
    try:
        async for message in websocket:
            timestamp = datetime.now().strftime('%H:%M:%S')
            try:
                data = json.loads(message)
                if data.get('type') == 'sms':
                    from_num = data.get('from', 'неизвестно')
                    text = data.get('text', '')
                    print(f"[{timestamp}] 📨 SMS от {from_num}: {text}")
                    await send_to_telegram(from_num, text)
                elif data.get('type') == 'info':
                    print(f"[{timestamp}] ℹ️ {data.get('data')}")
            except:
                print(f"[{timestamp}] 📦 Данные: {len(message)} байт")
                
    except websockets.exceptions.ConnectionClosed:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ Клиент отключился")
    finally:
        connected_clients.remove(websocket)

async def start_websocket():
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("🚀 WebSocket сервер на порту 8765")
        await asyncio.Future()

def run_flask():
    app.run(host="0.0.0.0", port=8080, debug=False)

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    asyncio.run(start_websocket())