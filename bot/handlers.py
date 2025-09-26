"""
Обработчики команд и сообщений бота
"""

import json
import os
from typing import Dict

from .telegram_api import send_message, send_photo
from .geocoding import get_city_coordinates, get_location_name
from .weather_api import get_weather
from .clothing import get_clothing_recommendation
from .messages import format_weather_message
from .characters import get_character_image_path, get_temperature_description
from .city_logger import log_city_request


def process_start_command(chat_id: int):
    """Обработка команды /start"""
    welcome_text = """🌤️  *Добро пожаловать в Weather Bot!*

Получите *актуальный прогноз погоды* и рекомендации по одежде для любого города.

📍 *Отправьте геолокацию* или напишите название города *вручную*.

С трепетом, [Команда Биг Ловели](https://t.me/link_blv)"""
    
    # Создаем клавиатуру с кнопкой геолокации
    keyboard = {
        "keyboard": [
            [{
                "text": "📍 Отправить мою геолокацию", 
                "request_location": True
            }],
            ["🏙️ Ввести город вручную"]
        ],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    
    keyboard_json = json.dumps(keyboard)
    
    # Путь к приветственному изображению
    photo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'welcome.webp')
    
    # Отправляем фото с текстом
    if os.path.exists(photo_path):
        send_photo(chat_id, photo_path, welcome_text, keyboard_json)
    else:
        # Если файл не найден, отправляем только текст
        send_message(chat_id, welcome_text, keyboard_json)


def process_weather_command(chat_id: int):
    """Обработка команды /weather"""
    keyboard = {
        "keyboard": [
            [{
                "text": "📍 Отправить мою геолокацию", 
                "request_location": True
            }],
            ["🏙️ Ввести город вручную"]
        ],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    
    keyboard_json = json.dumps(keyboard)
    send_message(chat_id, "📍 Выберите способ указания местоположения:", keyboard_json)


def process_location(chat_id: int, location: Dict):
    """Обработка геолокации"""
    latitude = location['latitude']
    longitude = location['longitude']
    
    send_message(chat_id, "🔄 Получаю прогноз погоды...")
    
    # Получаем название населенного пункта
    location_name = get_location_name(latitude, longitude)
    
    # Логируем запрос города (для геолокации)
    if location_name and location_name != f"Координаты: {latitude:.2f}, {longitude:.2f}":
        log_city_request(location_name)
    
    # Получаем погоду
    weather = get_weather(latitude, longitude)
    
    if weather:
        # Получаем рекомендации по одежде с учетом ветра и вероятности дождя
        clothing = get_clothing_recommendation(weather["avg_temp"], weather["wind_speed"], weather["precipitation_probability"])
        
        # Получаем путь к изображению персонажа
        character_image = get_character_image_path(weather)
        temp_desc = get_temperature_description(weather)
        print(f"🎨 Выбрано изображение для температуры: {temp_desc}")
        
        # Форматируем сообщение
        weather_message = format_weather_message(location_name, weather, clothing)
        
        # Отправляем изображение с прогнозом или только текст
        if character_image:
            send_photo(chat_id, character_image, weather_message)
        else:
            send_message(chat_id, weather_message)
    else:
        send_message(chat_id, "❌ Не удалось получить данные о погоде. Попробуйте позже.")


def process_city_name(chat_id: int, city_name: str):
    """Обработка названия города"""
    print(f"🌍 Начинаю обработку города: {city_name}")
    
    # Пытаемся найти координаты города
    print(f"📍 Ищу координаты для города: {city_name}")
    coordinates = get_city_coordinates(city_name)
    
    if coordinates:
        latitude, longitude = coordinates
        print(f"✅ Координаты найдены: {latitude}, {longitude}")
        
        # Логируем запрос города
        log_city_request(city_name)
        
        send_message(chat_id, f"🔄 Получаю прогноз для города {city_name}...")
        
        # Получаем погоду
        print(f"🌤️ Запрашиваю погоду для {city_name}")
        weather = get_weather(latitude, longitude)
        
        if weather:
            print(f"✅ Данные о погоде получены для {city_name}")
            # Получаем рекомендации по одежде с учетом ветра и вероятности дождя
            clothing = get_clothing_recommendation(weather["avg_temp"], weather["wind_speed"], weather["precipitation_probability"])
            print(f"👕 Рекомендации по одежде: {clothing}")
            
            # Получаем путь к изображению персонажа
            character_image = get_character_image_path(weather)
            temp_desc = get_temperature_description(weather)
            print(f"🎨 Выбрано изображение для температуры: {temp_desc}")
            
            # Форматируем сообщение
            weather_message = format_weather_message(city_name, weather, clothing)
            print(f"📝 Сообщение сформировано, длина: {len(weather_message)}")
            
            # Отправляем изображение с прогнозом или только текст
            if character_image:
                send_photo(chat_id, character_image, weather_message)
            else:
                send_message(chat_id, weather_message)
            print(f"✅ Сообщение отправлено для {city_name}")
        else:
            print(f"❌ Не удалось получить данные о погоде для {city_name}")
            send_message(chat_id, "❌ Не удалось получить данные о погоде. Попробуйте позже.")
    else:
        keyboard = {
            "keyboard": [
                [{
                    "text": "📍 Отправить мою геолокацию", 
                    "request_location": True
                }]
            ],
            "resize_keyboard": True,
            "one_time_keyboard": True
        }
        keyboard_json = json.dumps(keyboard)
        send_message(chat_id, f"❌ Город '{city_name}' не найден. Попробуйте еще раз или используйте геолокацию:", keyboard_json)


def process_manual_city_input(chat_id: int):
    """Обработка кнопки 'Ввести город вручную'"""
    # Убираем клавиатуру
    remove_keyboard = {"remove_keyboard": True}
    keyboard_json = json.dumps(remove_keyboard)
    send_message(chat_id, "🏙️ Введите название вашего города:", keyboard_json)


def process_unknown_command(chat_id: int):
    """Обработка неизвестной команды"""
    keyboard = {
        "keyboard": [
            [{
                "text": "📍 Отправить мою геолокацию", 
                "request_location": True
            }]
        ],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    keyboard_json = json.dumps(keyboard)
    send_message(chat_id, "ℹ️ Отправьте /start для начала работы с ботом или используйте кнопку ниже для отправки геолокации:", keyboard_json)


def process_update(update: Dict):
    """Главный обработчик обновлений"""
    if 'message' not in update:
        return
        
    message = update['message']
    chat_id = message['chat']['id']
    
    # Обработка команды /start
    if message.get('text') == '/start':
        process_start_command(chat_id)
        
    # Обработка геолокации
    elif 'location' in message:
        process_location(chat_id, message['location'])
            
    # Обработка команды /weather
    elif message.get('text') == '/weather':
        process_weather_command(chat_id)
        
    # Обработка кнопки "Ввести город вручную"
    elif message.get('text') == '🏙️ Ввести город вручную':
        process_manual_city_input(chat_id)
        
    else:
        # Проверяем, не является ли это названием города
        text = message.get('text', '').strip()
        if len(text) > 2 and not text.startswith('/'):
            process_city_name(chat_id, text)
        else:
            process_unknown_command(chat_id)