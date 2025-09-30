"""
Модуль для создания inline-клавиатур с быстрым выбором городов
"""

import json
import base64
import hashlib
from typing import List, Dict, Optional
from .city_utils import normalize_city_name_for_display


def safe_callback_data(prefix: str, city_name: str) -> str:
    """
    Создает безопасный callback_data для кнопок
    Ограничивает длину до 64 байт и переводит в ASCII
    """
    import hashlib
    
    # Для длинных названий используем хеш
    callback_base = f"{prefix}_{city_name}"
    
    if len(callback_base.encode('utf-8')) > 60:
        # Создаем короткий хеш от названия города
        city_hash = hashlib.md5(city_name.encode('utf-8')).hexdigest()[:10]
        callback = f"{prefix}_{city_hash}"
    else:
        # Заменяем проблемные символы
        clean_city = city_name
        # Заменяем русские буквы на латинские аналоги
        ru_to_en = {
            'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
            'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
            'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
            'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
            'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'
        }
        
        clean_city = city_name.lower()
        for ru, en in ru_to_en.items():
            clean_city = clean_city.replace(ru, en)
        
        # Заменяем оставшиеся проблемные символы
        clean_city = (clean_city.replace(" ", "_")
                               .replace("-", "_")
                               .replace(".", "_")
                               .replace(",", "_"))
        
        callback = f"{prefix}_{clean_city}"
        
        # Если всё ещё длинный, обрезаем
        if len(callback) > 60:
            max_city_len = 60 - len(prefix) - 1
            clean_city = clean_city[:max_city_len]
            callback = f"{prefix}_{clean_city}"
    
    return callback


# Глобальный кеш для маппинга хешей к названиям городов
_hash_to_city_cache = {}

def format_city_name(city_name: str) -> str:
    """
    Форматирует название города для отображения:
    - Переводит английские названия на русский
    - Первая буква заглавная, остальные строчные
    - Убирает лишние пробелы
    """
    return normalize_city_name_for_display(city_name)

def get_unique_recent_cities(recent_cities: List[str], max_count: int = 2) -> List[str]:
    """
    Возвращает список уникальных недавних городов без дубликатов
    """
    seen = set()
    unique_cities = []
    
    for city in recent_cities:
        city_lower = city.strip().lower()
        if city_lower not in seen:
            seen.add(city_lower)
            unique_cities.append(city)
            if len(unique_cities) >= max_count:
                break
    
    return unique_cities

def get_filtered_recent_cities(recent_cities: List[str], favorite_cities: List[str]) -> List[str]:
    """
    Возвращает один недавний город с учетом избранных:
    - Если последний недавний город не в избранных, возвращаем его
    - Если последний недавний город в избранных, ищем первый НЕ избранный среди недавних
    - Если все недавние города избранные, не показываем недавние вообще
    - Всегда возвращаем только 1 город или пустой список
    """
    if not recent_cities:
        return []
    
    # Получаем все уникальные недавние города (до 5 для выбора)
    unique_recent = get_unique_recent_cities(recent_cities, 5)
    
    if not unique_recent:
        return []
    
    # Приводим избранные к нижнему регистру для сравнения
    favorite_cities_lower = [city.strip().lower() for city in favorite_cities]
    
    # Ищем первый недавний город, который НЕ в избранных
    for city in unique_recent:
        if city.strip().lower() not in favorite_cities_lower:
            return [city]
    
    # Если все недавние города в избранных, не показываем недавние
    return []
    return []

def restore_city_name(callback_data: str, prefix: str) -> str:
    """
    Восстанавливает название города из callback_data
    """
    if callback_data.startswith(f"{prefix}_"):
        encoded_city = callback_data[len(prefix) + 1:]
        
        # Если это хеш (10 символов, только hex), ищем в кеше
        if len(encoded_city) == 10 and all(c in '0123456789abcdef' for c in encoded_city):
            return _hash_to_city_cache.get(encoded_city, encoded_city)
        
        # Иначе восстанавливаем из транслитерации
        city_name = encoded_city.replace("_", " ")
        
        # Попытка восстановить некоторые русские названия
        en_to_ru = {
            'moscow': 'Москва', 'spb': 'Санкт-Петербург', 'kazan': 'Казань',
            'ekaterinburg': 'Екатеринбург', 'novosibirsk': 'Новосибирск'
        }
        
        return en_to_ru.get(city_name.lower(), city_name)
    
    return callback_data


class InlineKeyboard:
    """Класс для создания inline-клавиатур"""
    
    @staticmethod
    def create_city_selection_keyboard(recent_cities: List[str], 
                                     favorite_cities: List[str], 
                                     show_location_button: bool = True) -> Dict:
        """
        Создает клавиатуру для быстрого выбора городов
        
        Args:
            recent_cities: Список недавних городов
            favorite_cities: Список избранных городов  
            show_location_button: Показывать ли кнопку геолокации
            
        Returns:
            Словарь с inline_keyboard
        """
        keyboard = []
        
        # Получаем отфильтрованные недавние города (только 1 с учетом избранных)
        filtered_recent = get_filtered_recent_cities(recent_cities, favorite_cities)
        
        # Добавляем недавний город (только 1)
        if filtered_recent:
            city = filtered_recent[0]
            formatted_city = format_city_name(city)
            keyboard.append([{
                "text": f"🏙️ {formatted_city}", 
                "callback_data": safe_callback_data("city_recent", city)
            }])
        
        # Добавляем избранные города
        if favorite_cities:
            # Разбиваем города по 2 в строке
            for i in range(0, len(favorite_cities), 2):
                row = []
                for j in range(2):
                    if i + j < len(favorite_cities):
                        city = favorite_cities[i + j]
                        formatted_city = format_city_name(city)
                        row.append({
                            "text": f"⭐ {formatted_city}", 
                            "callback_data": safe_callback_data("city_fav", city)
                        })
                keyboard.append(row)
        
        # Кнопки действий (без разделителей)
        action_row = []
        if show_location_button:
            action_row.append({"text": "📍 Геолокация", "callback_data": "request_location"})
        
        action_row.append({"text": "⚙️ Управление", "callback_data": "manage_cities"})
        
        if action_row:
            keyboard.append(action_row)
        
        return {"inline_keyboard": keyboard}
    
    @staticmethod
    def create_city_management_keyboard(city_name: str, is_favorite: bool, exclude_buttons: List[str] = None) -> Dict:
        """
        Создает клавиатуру для управления городом
        
        Args:
            city_name: Название города
            is_favorite: Является ли город избранным
            exclude_buttons: Список кнопок для исключения ('today', 'tomorrow', 'week')
            
        Returns:
            Словарь с inline_keyboard
        """
        if exclude_buttons is None:
            exclude_buttons = []
        keyboard = []
        
        if is_favorite:
            keyboard.append([{
                "text": "💔 Удалить из избранного", 
                "callback_data": safe_callback_data("unfav", city_name)
            }])
        else:
            keyboard.append([{
                "text": "⭐ Добавить в избранное", 
                "callback_data": safe_callback_data("fav", city_name)
            }])
        
        # Кнопки прогноза
        forecast_buttons = []
        if "today" not in exclude_buttons:
            forecast_buttons.append({"text": "☀️ Сегодня", "callback_data": safe_callback_data("today", city_name)})
        if "tomorrow" not in exclude_buttons:
            forecast_buttons.append({"text": "🌅 Завтра", "callback_data": safe_callback_data("tomorrow", city_name)})
        
        if forecast_buttons:  # Добавляем строку только если есть кнопки
            keyboard.append(forecast_buttons)

        # Кнопка недельного прогноза
        if "week" not in exclude_buttons:
            keyboard.append([
                {"text": "📅 На неделю", "callback_data": safe_callback_data("week", city_name)}
            ])
        
        keyboard.append([
            {"text": "🔙 Назад", "callback_data": "back_to_cities"}
        ])
        
        return {"inline_keyboard": keyboard}
    
    @staticmethod
    def create_favorites_management_keyboard(favorites: List[str]) -> Dict:
        """
        Создает клавиатуру для управления избранными городами
        
        Args:
            favorites: Список избранных городов
            
        Returns:
            Словарь с inline_keyboard
        """
        keyboard = []
        
        if favorites:
            keyboard.append([{"text": "⭐ Ваши избранные города:", "callback_data": "header_fav_manage"}])
            
            for city in favorites:
                keyboard.append([{
                    "text": f"💔 {city}", 
                    "callback_data": safe_callback_data("remove_fav", city)
                }])
        else:
            keyboard.append([{"text": "У вас пока нет избранных городов", "callback_data": "no_favorites"}])
        
        keyboard.append([
            {"text": "🔙 Назад", "callback_data": "back_to_cities"}
        ])
        
        return {"inline_keyboard": keyboard}
    
    @staticmethod
    def create_forecast_period_keyboard(city_name: str) -> Dict:
        """
        Создает клавиатуру для выбора периода прогноза
        
        Args:
            city_name: Название города
            
        Returns:
            Словарь с inline_keyboard  
        """
        keyboard = [
            [
                {"text": "☀️ Сегодня", "callback_data": safe_callback_data("forecast_today", city_name)},
                {"text": "🌅 Завтра", "callback_data": safe_callback_data("forecast_tomorrow", city_name)}
            ],
            [
                {"text": "📅 На неделю", "callback_data": safe_callback_data("forecast_week", city_name)}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_cities"}
            ]
        ]
        
        return {"inline_keyboard": keyboard}
    
    @staticmethod 
    def create_simple_back_keyboard() -> Dict:
        """Создает простую клавиатуру с кнопкой 'Назад'"""
        return {
            "inline_keyboard": [[
                {"text": "🔙 Назад", "callback_data": "back_to_cities"}
            ]]
        }
    
    @staticmethod
    def create_welcome_keyboard() -> Dict:
        """Создает клавиатуру приветствия"""
        return {
            "inline_keyboard": [
                [
                    {"text": "🌤️ Погода", "callback_data": "get_weather"},
                    {"text": "⚙️ Настройки", "callback_data": "settings"}
                ]
            ]
        }


def format_inline_keyboard(keyboard_dict: Dict) -> str:
    """
    Форматирует inline клавиатуру в JSON строку для отправки
    
    Args:
        keyboard_dict: Словарь с клавиатурой
        
    Returns:
        JSON строка
    """
    return json.dumps(keyboard_dict, ensure_ascii=False)