"""
Утилиты для работы с названиями городов
"""

import csv
import os
from typing import Dict, Optional

# Глобальный кэш для переводов городов
_city_translations_cache: Optional[Dict[str, str]] = None


def load_city_translations() -> Dict[str, str]:
    """
    Загружает переводы городов из CSV файла с кэшированием
    """
    global _city_translations_cache
    
    if _city_translations_cache is not None:
        return _city_translations_cache
    
    _city_translations_cache = {}
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cities_database.csv')
    
    if not os.path.exists(csv_path):
        print(f"⚠️ Файл {csv_path} не найден, используем резервный список")
        _city_translations_cache = get_fallback_translations()
        return _city_translations_cache
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                english_name = row['english_name'].lower().strip()
                russian_name = row['russian_name'].strip()
                _city_translations_cache[english_name] = russian_name
        
        print(f"✅ Загружено {len(_city_translations_cache)} переводов городов из CSV")
    except Exception as e:
        print(f"❌ Ошибка загрузки CSV: {e}")
        _city_translations_cache = get_fallback_translations()
    
    return _city_translations_cache


def get_fallback_translations() -> Dict[str, str]:
    """
    Резервный список переводов на случай проблем с CSV
    """
    return {
        'moscow': 'Москва',
        'saint petersburg': 'Санкт-Петербург', 
        'st petersburg': 'Санкт-Петербург',
        'spb': 'СПб',
        'kazan': 'Казань',
        'ekaterinburg': 'Екатеринбург',
        'yekaterinburg': 'Екатеринбург', 
        'novosibirsk': 'Новосибирск',
        'dubai': 'Дубай',
        'dubay': 'Дубай',
        'new york': 'Нью-Йорк',
        'london': 'Лондон',
        'paris': 'Париж',
        'tokyo': 'Токио',
        'beijing': 'Пекин',
        'berlin': 'Берлин',
        'innopolis': 'Иннополис',
    }


def normalize_city_name_for_display(city_name: str) -> str:
    """
    Нормализует название города для отображения пользователю
    Переводит популярные английские названия обратно в русские
    """
    if not city_name:
        return city_name
    
    # Получаем переводы из CSV (с кэшированием)
    translations = load_city_translations()
    
    # Приводим к нижнему регистру для поиска
    city_lower = city_name.lower().strip()
    
    # Проверяем, есть ли перевод
    if city_lower in translations:
        return translations[city_lower]
    
    # Если нет перевода, форматируем красиво
    return format_city_name_display(city_name)


def format_city_name_display(city_name: str) -> str:
    """
    Форматирует название города для красивого отображения
    - Первая буква заглавная
    - Остальные строчные  
    - Убирает лишние пробелы
    """
    if not city_name:
        return city_name
        
    return city_name.strip().capitalize()


def should_translate_city_name(city_name: str) -> bool:
    """
    Определяет, нужно ли переводить название города с английского
    """
    if not city_name:
        return False
    
    # Если в названии есть только латинские символы - возможно нужен перевод
    return city_name.isascii() and city_name.isalpha()


def get_city_stats() -> Dict[str, int]:
    """
    Возвращает статистику по базе данных городов
    """
    translations = load_city_translations()
    return {
        'total_cities': len(translations),
        'cache_loaded': _city_translations_cache is not None
    }