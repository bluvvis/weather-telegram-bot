"""
Обработчики команд и сообщений бота
"""

import json
import os
from typing import Dict

from .telegram_api import send_message, send_photo
from .panel_manager import panel_manager
from .geocoding import get_city_coordinates, get_location_name
from .weather_charts import create_simple_week_chart, cleanup_old_charts
from .city_utils import normalize_city_name_for_display
from .weather_api import get_weather, get_weather_for_period, get_weather_multi_day
from .clothing import get_clothing_recommendation
from .messages import format_weather_message, format_tomorrow_weather_message, format_week_weather_message, format_short_weather_message
from .characters import get_character_image_path, get_temperature_description
from .city_logger import log_city_request
from .user_data import user_manager
from .keyboards import InlineKeyboard, restore_city_name, format_inline_keyboard
from .telegram_api import send_message, send_photo


def process_start_command(chat_id: int):
    """Обработка команды /start"""
    user_id = str(chat_id)
    
    # Получаем данные пользователя для персонализации
    recent_cities = user_manager.get_recent(user_id, 5)  # Увеличиваем для лучшей фильтрации
    favorite_cities = user_manager.get_favorites(user_id)
    
    welcome_text = """🌤️ *Добро пожаловать в Weather Bot!*

Получите *актуальный прогноз погоды* и рекомендации по одежде для любого города.

📍 *Отправьте геолокацию*, выберите из *списка ниже* или *напишите в чат* Ваш город 👇

С трепетом, [Команда Биг Ловели](https://t.me/link_blv)"""
    
    # Создаем inline-клавиатуру с быстрым выбором
    inline_keyboard = InlineKeyboard.create_city_selection_keyboard(
        recent_cities, 
        favorite_cities
    )
    
    # Путь к приветственному изображению
    photo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'welcome.webp')
    
    # Отправляем фото с текстом и inline-клавиатурой
    if os.path.exists(photo_path):
        send_photo(chat_id, photo_path, welcome_text, format_inline_keyboard(inline_keyboard))
    else:
        # Если файл не найден, отправляем только текст
        send_message(chat_id, welcome_text, format_inline_keyboard(inline_keyboard))


def process_today_command(chat_id: int, city_name: str = None):
    """Обработка команды /today"""
    user_id = str(chat_id)
    
    if not city_name:
        city_name = user_manager.get_last_city(user_id)
        
    if not city_name:
        send_message(chat_id, "❌ Не указан город. Отправьте /start для выбора города.")
        return
        
    process_weather_for_period(chat_id, city_name, "today")


def process_tomorrow_command(chat_id: int, city_name: str = None):
    """Обработка команды /tomorrow"""
    user_id = str(chat_id)
    
    if not city_name:
        city_name = user_manager.get_last_city(user_id)
        
    if not city_name:
        send_message(chat_id, "❌ Не указан город. Отправьте /start для выбора города.")
        return
        
    process_weather_for_period(chat_id, city_name, "tomorrow")


def process_week_command(chat_id: int, city_name: str = None):
    """Обработка команды /week"""
    user_id = str(chat_id)
    
    if not city_name:
        city_name = user_manager.get_last_city(user_id)
        
    if not city_name:
        send_message(chat_id, "❌ Не указан город. Отправьте /start для выбора города.")
        return
        
    process_weather_for_period(chat_id, city_name, "week")


def process_weather_for_period(chat_id: int, city_name: str, period: str):
    """Получение прогноза погоды на определенный период"""
    user_id = str(chat_id)
    
    # Получаем координаты города
    coordinates = get_city_coordinates(city_name)
    if not coordinates:
        send_message(chat_id, f"❌ Город '{city_name}' не найден. Проверьте правильность написания.")
        return
        
    latitude, longitude = coordinates
    
    send_message(chat_id, "🔄 Получаю прогноз погоды...")
    
    if period == "week":
        # Прогноз на неделю
        week_weather = get_weather_multi_day(latitude, longitude, 7)
        if week_weather:
            # Создаем график
            print("📊 Создаю график прогноза на неделю...")
            try:
                # Подготавливаем данные для графика
                days = []
                temps = []
                weather_codes = []
                
                # Названия дней недели
                day_names = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
                
                from datetime import datetime, timedelta
                today = datetime.now()
                
                for i, day_data in enumerate(week_weather):
                    # Используем день недели
                    current_day = (today + timedelta(days=i)).weekday()
                    days.append(day_names[current_day])
                    
                    # Используем среднюю температуру дня
                    temps.append(day_data.get('avg_temp', 0))
                    
                    # Используем преобладающий код погоды дня
                    day_weather_code = day_data.get('day', {}).get('emoji', '⛅')
                    
                    # Преобразуем эмодзи обратно в код (упрощенно)
                    if '☀️' in str(day_weather_code):
                        weather_codes.append(0)  # Ясно
                    elif '⛅' in str(day_weather_code):
                        weather_codes.append(2)  # Частичная облачность  
                    elif '🌧️' in str(day_weather_code):
                        weather_codes.append(61) # Дождь
                    elif '🌨️' in str(day_weather_code):
                        weather_codes.append(71) # Снег
                    elif '⛈️' in str(day_weather_code):
                        weather_codes.append(95) # Гроза
                    else:
                        weather_codes.append(2)  # По умолчанию частичная облачность
                
                print(f"📊 Данные для графика: дни={days}, температуры={temps}, коды={weather_codes}")
                
                chart_path = create_simple_week_chart(days, temps, weather_codes, city_name)
                
                # Отправляем график с прогнозом в подписи
                message = format_week_weather_message(city_name, week_weather)
                if os.path.exists(chart_path):
                    send_photo(chat_id, chart_path, message)
                    print("✅ График отправлен с прогнозом")
                else:
                    # Если график не создался, отправляем только текст
                    send_message(chat_id, message)
                    print("⚠️ График не создан, отправлен только текст")
                
                # Очищаем старые графики
                cleanup_old_charts()
                
            except Exception as e:
                print(f"❌ Ошибка создания графика: {e}")
                # В случае ошибки отправляем только текстовый прогноз
                message = format_week_weather_message(city_name, week_weather)
                send_message(chat_id, message)
            
            # Добавляем в недавние
            user_manager.add_to_recent(user_id, city_name)
            log_city_request(city_name)
        else:
            send_message(chat_id, "❌ Не удалось получить прогноз на неделю. Попробуйте позже.")
    else:
        # Прогноз на сегодня или завтра
        weather = get_weather_for_period(latitude, longitude, period)
        if weather:
            clothing = get_clothing_recommendation(
                weather['avg_temp'], 
                weather['wind_speed'], 
                weather['precipitation_probability']
            )
            
            if period == "tomorrow":
                message = format_tomorrow_weather_message(city_name, weather, clothing)
            else:  # today
                message = format_weather_message(city_name, weather, clothing)
                
            # Отправляем сообщение с погодой и изображением персонажа
            if period in ["today", "tomorrow"]:
                character_path = get_character_image_path(weather)
                if character_path and os.path.exists(character_path):
                    # Отправляем фото с подробным прогнозом в качестве подписи
                    send_photo(chat_id, character_path, message)
                else:
                    # Если нет изображения, отправляем только текст
                    send_message(chat_id, message)
            else:
                # Для недельного прогноза только текст
                send_message(chat_id, message)
                    
            # Добавляем в недавние
            user_manager.add_to_recent(user_id, city_name)
            log_city_request(city_name)
        else:
            send_message(chat_id, "❌ Не удалось получить прогноз погоды. Попробуйте позже.")


def process_location(chat_id: int, location: Dict):
    """Обработка геолокации"""
    user_id = str(chat_id)  # Объявляем user_id в начале функции
    latitude = location['latitude']
    longitude = location['longitude']
    
    send_message(chat_id, "🔄 Определяю местоположение и получаю прогноз погоды...")
    
    # Получаем название города по координатам
    location_name = get_location_name(latitude, longitude)
    if not location_name:
        location_name = f"📍 {latitude:.4f}, {longitude:.4f}"
    
    # Получаем прогноз погоды
    weather = get_weather(latitude, longitude)
    if not weather:
        send_message(chat_id, "❌ Не удалось получить данные о погоде. Попробуйте позже.")
        return
    
    # Получаем рекомендации по одежде
    clothing = get_clothing_recommendation(
        weather['avg_temp'], 
        weather['wind_speed'], 
        weather['precipitation_probability']
    )
    
    # Форматируем и отправляем сообщение с изображением
    message = format_weather_message(location_name, weather, clothing)
    character_path = get_character_image_path(weather)
    if character_path and os.path.exists(character_path):
        # Отправляем фото с прогнозом в качестве подписи
        send_photo(chat_id, character_path, message)
    else:
        # Если нет изображения, отправляем только текст
        send_message(chat_id, message)
    
    # Создаем inline-клавиатуру для управления городом (исключаем "Сегодня", т.к. уже показан)
    panel_manager.clear_old_panels(chat_id)  # Очищаем старые панели
    is_favorite = user_manager.is_favorite(user_id, location_name)
    management_keyboard = InlineKeyboard.create_city_management_keyboard(location_name, is_favorite, ["today"])
    message_id = send_message(chat_id, "⚙️ Управление городом:", format_inline_keyboard(management_keyboard))
    if message_id is not None:
        panel_manager.add_panel(chat_id, message_id)
    
    # Добавляем в недавние и логируем
    user_manager.add_to_recent(user_id, location_name)
    log_city_request(location_name)


def process_city_name(chat_id: int, city_name: str):
    """Обработка названия города"""
    user_id = str(chat_id)
    
    # Получаем координаты города
    coordinates = get_city_coordinates(city_name)
    if not coordinates:
        send_message(chat_id, f"❌ Город '{city_name}' не найден. Проверьте правильность написания.")
        return
    
    latitude, longitude = coordinates
    
    send_message(chat_id, "🔄 Получаю прогноз погоды...")
    
    # Получаем прогноз погоды
    weather = get_weather(latitude, longitude)
    if not weather:
        send_message(chat_id, "❌ Не удалось получить данные о погоде. Попробуйте позже.")
        return
    
    # Получаем рекомендации по одежде
    clothing = get_clothing_recommendation(
        weather['avg_temp'], 
        weather['wind_speed'], 
        weather['precipitation_probability']
    )
    
    # Форматируем и отправляем сообщение с изображением
    message = format_weather_message(city_name, weather, clothing)
    character_path = get_character_image_path(weather)
    if character_path and os.path.exists(character_path):
        # Отправляем фото с прогнозом в качестве подписи
        send_photo(chat_id, character_path, message)
    else:
        # Если нет изображения, отправляем только текст
        send_message(chat_id, message)
    
    # Создаем inline-клавиатуру для управления городом (исключаем "Сегодня", т.к. уже показан)
    panel_manager.clear_old_panels(chat_id)  # Очищаем старые панели
    is_favorite = user_manager.is_favorite(user_id, city_name)
    management_keyboard = InlineKeyboard.create_city_management_keyboard(city_name, is_favorite, ["today"])
    message_id = send_message(chat_id, "⚙️ Управление городом:", format_inline_keyboard(management_keyboard))
    if message_id is not None:
        panel_manager.add_panel(chat_id, message_id)
    
    # Добавляем в недавние и логируем
    user_manager.add_to_recent(user_id, city_name)
    log_city_request(city_name)


def process_weather_command(chat_id: int):
    """Обработка команды /weather"""
    user_id = str(chat_id)
    recent_cities = user_manager.get_recent(user_id, 5)
    favorite_cities = user_manager.get_favorites(user_id)
    
    # Очищаем старые панели
    panel_manager.clear_old_panels(chat_id)
    
    if recent_cities or favorite_cities:
        keyboard = InlineKeyboard.create_city_selection_keyboard(recent_cities, favorite_cities)
        message_id = send_message(chat_id, "🌤️ Выберите город для прогноза:", format_inline_keyboard(keyboard))
        if message_id is not None:
            panel_manager.add_panel(chat_id, message_id)
    else:
        keyboard = {
            "keyboard": [[{
                "text": "📍 Геолокация", 
                "request_location": True
            }]],
            "resize_keyboard": True,
            "one_time_keyboard": True
        }
        send_message(chat_id, "📍 Отправьте геолокацию или напишите название города.", json.dumps(keyboard))


def process_manual_city_input(chat_id: int):
    """Обработка кнопки ввода города вручную"""
    send_message(chat_id, "🏙️ Напишите название города, для которого хотите узнать прогноз погоды.")


def process_callback_query(chat_id: int, callback_data: str, message_id: int = None):
    """Обработка callback запросов от inline кнопок"""
    user_id = str(chat_id)
    
    try:
        if callback_data.startswith("city_"):
            # Быстрый выбор города
            parts = callback_data.split("_", 2)
            if len(parts) >= 3:
                city_type, source, encoded_city = parts[0], parts[1], parts[2]
                city_name = restore_city_name(callback_data, f"{city_type}_{source}")
                process_city_name(chat_id, city_name)
                
        elif callback_data.startswith("fav_"):
            # Добавить в избранное
            city_name = restore_city_name(callback_data, "fav")
            if user_manager.add_favorite(user_id, city_name):
                send_message(chat_id, f"⭐ Город '{city_name}' добавлен в избранное!")
            else:
                send_message(chat_id, f"ℹ️ Город '{city_name}' уже в избранном.")
                
        elif callback_data.startswith("unfav_"):
            # Удалить из избранного
            city_name = restore_city_name(callback_data, "unfav")
            if user_manager.remove_favorite(user_id, city_name):
                send_message(chat_id, f"💔 Город '{city_name}' удален из избранного.")
            else:
                send_message(chat_id, f"ℹ️ Город '{city_name}' не найден в избранном.")
                
        elif callback_data.startswith("today_"):
            # Прогноз на сегодня
            city_name = restore_city_name(callback_data, "today")
            process_weather_for_period(chat_id, city_name, "today")
            
            # Очищаем старые панели и отправляем новую панель управления (исключаем кнопку "Сегодня")
            panel_manager.clear_old_panels(chat_id)
            is_favorite = user_manager.is_favorite(user_id, city_name)
            management_keyboard = InlineKeyboard.create_city_management_keyboard(city_name, is_favorite, ["today"])
            message_id = send_message(chat_id, "⚙️ Управление городом:", format_inline_keyboard(management_keyboard))
            if message_id is not None:
                panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data.startswith("tomorrow_"):
            # Прогноз на завтра
            city_name = restore_city_name(callback_data, "tomorrow")
            process_weather_for_period(chat_id, city_name, "tomorrow")
            
            # Очищаем старые панели и отправляем новую панель управления (исключаем кнопку "Завтра")
            panel_manager.clear_old_panels(chat_id)
            is_favorite = user_manager.is_favorite(user_id, city_name)
            management_keyboard = InlineKeyboard.create_city_management_keyboard(city_name, is_favorite, ["tomorrow"])
            message_id = send_message(chat_id, "⚙️ Управление городом:", format_inline_keyboard(management_keyboard))
            if message_id is not None:
                panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data.startswith("week_"):
            # Прогноз на неделю
            city_name = restore_city_name(callback_data, "week")
            process_weather_for_period(chat_id, city_name, "week")
            
            # Очищаем старые панели и отправляем новую панель управления (исключаем кнопку "На неделю")
            panel_manager.clear_old_panels(chat_id)
            is_favorite = user_manager.is_favorite(user_id, city_name)
            management_keyboard = InlineKeyboard.create_city_management_keyboard(city_name, is_favorite, ["week"])
            message_id = send_message(chat_id, "⚙️ Управление городом:", format_inline_keyboard(management_keyboard))
            if message_id is not None:
                panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data == "get_weather":
            # Очищаем старые панели и показываем выбор городов
            panel_manager.clear_old_panels(chat_id)
            recent_cities = user_manager.get_recent(user_id, 5)
            favorite_cities = user_manager.get_favorites(user_id)
            
            if recent_cities or favorite_cities:
                keyboard = InlineKeyboard.create_city_selection_keyboard(recent_cities, favorite_cities)
                message_id = send_message(chat_id, "🌤️ Выберите город для прогноза:", format_inline_keyboard(keyboard))
                if message_id is not None:
                    panel_manager.add_panel(chat_id, message_id)
            else:
                send_message(chat_id, "📍 Отправьте геолокацию или напишите название города.")
                
        elif callback_data == "manage_cities":
            # Управление избранными городами
            panel_manager.clear_old_panels(chat_id)  # Очищаем старые панели
            favorites = user_manager.get_favorites(user_id)
            keyboard = InlineKeyboard.create_favorites_management_keyboard(favorites)
            message_id = send_message(chat_id, "⚙️ Управление избранными городами:", format_inline_keyboard(keyboard))
            if message_id is not None:
                panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data.startswith("remove_fav_"):
            # Удалить из избранного через управление
            city_name = restore_city_name(callback_data, "remove_fav")
            if user_manager.remove_favorite(user_id, city_name):
                send_message(chat_id, f"💔 Город '{city_name}' удален из избранного.")
                # Обновляем клавиатуру
                panel_manager.clear_old_panels(chat_id)  # Очищаем старые панели перед обновлением
                favorites = user_manager.get_favorites(user_id)
                keyboard = InlineKeyboard.create_favorites_management_keyboard(favorites)
                message_id = send_message(chat_id, "⚙️ Управление избранными городами:", format_inline_keyboard(keyboard))
                if message_id is not None:
                    panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data == "back_to_cities":
            # Возврат к выбору городов
            panel_manager.clear_old_panels(chat_id)  # Очищаем старые панели
            recent_cities = user_manager.get_recent(user_id, 5)
            favorite_cities = user_manager.get_favorites(user_id)
            keyboard = InlineKeyboard.create_city_selection_keyboard(recent_cities, favorite_cities)
            message_id = send_message(chat_id, "🌤️ Выберите город для прогноза:", format_inline_keyboard(keyboard))
            if message_id is not None:
                panel_manager.add_panel(chat_id, message_id)
            
        elif callback_data == "request_location":
            # Запрос геолокации
            keyboard = {
                "keyboard": [[{
                    "text": "📍 Геолокация", 
                    "request_location": True
                }]],
                "resize_keyboard": True,
                "one_time_keyboard": True
            }
            send_message(chat_id, "👇 Нажмите на кнопку ниже для отправки геолокации:", json.dumps(keyboard))
            
        else:
            # Неизвестный callback
            send_message(chat_id, "❓ Неизвестная команда. Отправьте /start для начала работы.")
            
    except Exception as e:
        print(f"❌ Ошибка обработки callback: {e}")
        send_message(chat_id, "❌ Произошла ошибка. Попробуйте еще раз.")


def process_unknown_command(chat_id: int):
    """Обработка неизвестных команд"""
    keyboard = {
        "keyboard": [
            [{
                "text": "📍 Геолокация", 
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
    # Обработка callback query от inline кнопок
    if 'callback_query' in update:
        callback_query = update['callback_query']
        chat_id = callback_query['message']['chat']['id']
        callback_data = callback_query['data']
        message_id = callback_query['message']['message_id']
        process_callback_query(chat_id, callback_data, message_id)
        return
        
    if 'message' not in update:
        return
        
    message = update['message']
    chat_id = message['chat']['id']
    
    # Обработка команд
    text = message.get('text', '').strip()
    
    if text == '/start':
        process_start_command(chat_id)
    elif text == '/weather':
        process_weather_command(chat_id)
    elif text == '/today':
        process_today_command(chat_id)
    elif text == '/tomorrow':
        process_tomorrow_command(chat_id)
    elif text == '/week':
        process_week_command(chat_id)
    # Обработка геолокации
    elif 'location' in message:
        process_location(chat_id, message['location'])
    # Обработка кнопки "Ввести город вручную" 
    elif text == '🏙️ Ввести город вручную':
        process_manual_city_input(chat_id)
    # Обработка названия города
    elif len(text) > 2 and not text.startswith('/'):
        process_city_name(chat_id, text)
    else:
        process_unknown_command(chat_id)
