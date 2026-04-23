import os
from datetime import datetime
from flask import Flask, request
import requests

app = Flask(__name__)

# ==================================================
# НАСТРОЙКИ — ваш токен уже вставлен
# ==================================================
VK_TOKEN = "vk1.a.z7XnYIKObc1BcliRWrga31yidn68VYemEqBNVtlxoV_SlqsY_DwZ2WL3wnLQACFZcCtB5SZNx_M-4gX_RHFdbjqcH8QNkgUoq1LFDUB8lVqxo2D2XRkU3MzXBuSop0srpWgr3anNkHQg-it_srgbF20CbsVfIdR8Bek2zlNQmEGUlxjk8oduuN6LGRb05FLxXb_eRcJN2cQf176Eu4o6jQ"

# Код подтверждения — получите в настройках Callback API VK
CONFIRMATION_CODE = "замените_на_код_из_настроек_vk"
# ==================================================

def get_response_message():
    """
    Возвращает сообщение в зависимости от дня недели и времени
    """
    now = datetime.now()
    hour = now.hour
    weekday = now.weekday()  # Понедельник = 0, Воскресенье = 6
    
    # Случай 1: Рабочее время — Пн-Пт с 10:00 до 18:00 включительно
    if 0 <= weekday <= 4 and 10 <= hour <= 18:
        return "Здравствуйте! Напишите свой вопрос или обращение, первый освободившийся специалист вам ответит"
    
    # Случай 2: Суббота или воскресенье
    elif weekday >= 5:
        return "Здравствуйте! Вы можете написать сюда свой вопрос или обращение, мы ответим вам в рабочее время (с понедельника по пятницу с 10:00 до 18:00)"
    
    # Случай 3: Пятница после 18:00
    elif weekday == 4 and hour > 18:
        return "Здравствуйте! Вы можете написать сюда свой вопрос или обращение, мы ответим вам в рабочее время (с понедельника по пятницу с 10:00 до 18:00)"
    
    # Случай 4: Пн-Чт до 10:00 или после 18:00
    elif 0 <= weekday <= 3 and (hour < 10 or hour > 18):
        return "Здравствуйте! Тут вы можете написать свой вопрос или обращение, мы ответим вам в период с 10:00 до 18:00"
    
    # Запасной вариант (на всякий случай)
    else:
        return "Здравствуйте! Напишите свой вопрос, мы обязательно ответим"

def send_message(user_id, message):
    """Отправляет сообщение пользователю через VK API"""
    url = "https://api.vk.com/method/messages.send"
    params = {
        "user_id": user_id,
        "message": message,
        "access_token": VK_TOKEN,
        "v": "5.199",
        "random_id": 0
    }
    try:
        response = requests.get(url, params=params)
        print(f"Ответ VK API: {response.json()}")  # Для отладки
        return response.json()
    except Exception as e:
        print(f"Ошибка отправки: {e}")
        return None

def get_user_name(user_id):
    """Получает имя пользователя по его ID"""
    url = "https://api.vk.com/method/users.get"
    params = {
        "user_ids": user_id,
        "access_token": VK_TOKEN,
        "v": "5.199"
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data.get("response"):
            return data["response"][0].get("first_name", "друг")
    except:
        pass
    return "друг"

@app.route("/", methods=["POST"])
def handle_vk_callback():
    data = request.json
    
    # 1. Подтверждение сервера (confirmation)
    if data.get("type") == "confirmation":
        return CONFIRMATION_CODE
    
    # 2. Пользователь открыл диалог (message_allow)
    elif data.get("type") == "message_allow":
        user_id = data["object"]["user_id"]
        user_name = get_user_name(user_id)
        message = get_response_message()
        
        # Отправляем сообщение
        send_message(user_id, message)
        
        # Логируем для отладки
        print(f"[{datetime.now()}] Сообщение отправлено {user_name} ({user_id})")
        print(f"Текст: {message}")
        
        return "ok"
    
    # 3. Обычное входящее сообщение
    elif data.get("type") == "message_new":
        # Здесь можно добавить обработку ответов позже
        return "ok"
    
    return "ok"

# Для локального тестирования
# ТЕСТОВЫЙ БЛОК — проверяем логику без отправки сообщений
if __name__ == "__main__": app.run(host="0.0.0.0", port=8080)