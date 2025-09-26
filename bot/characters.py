"""
Выбор изображения персонажа на основе температуры
"""

import os
from typing import Optional


def calculate_weighted_temperature(weather: dict) -> float:
    """
    Расчет средневзвешенной температуры с акцентом на дневную температуру
    Формула: (утро + день*2 + вечер + ночь) / 5
    """
    morning = weather['morning']['temp']
    day = weather['day']['temp'] 
    evening = weather['evening']['temp']
    night = weather['night']['temp']
    
    weighted_temp = (morning + day * 2 + evening + night) / 5
    return weighted_temp


def get_character_image_path(weather: dict) -> Optional[str]:
    """
    Определяет путь к изображению персонажа на основе средневзвешенной температуры
    
    Температурные режимы:
    - Жара (+23°C и выше)
    - Тепло (18-22°C) 
    - Прохладно (10-17°C)
    - Холодно (0-9°C)
    - Мороз (-1 до -13°C)
    - Сильный мороз (ниже -13°C)
    """
    weighted_temp = calculate_weighted_temperature(weather)
    
    # Определяем название файла на основе температуры
    if weighted_temp >= 23:
        image_name = "жара.webp"
    elif weighted_temp >= 18:
        image_name = "тепло.webp"
    elif weighted_temp >= 10:
        image_name = "прохладно.webp"
    elif weighted_temp >= 0:
        image_name = "холодно.webp"
    elif weighted_temp >= -13:
        image_name = "мороз.webp"
    else:  # < -13°C
        image_name = "сильный_мороз.webp"
    
    # Формируем полный путь к файлу
    current_dir = os.path.dirname(os.path.dirname(__file__))  # Выходим из bot/ в корень
    image_path = os.path.join(current_dir, 'assets', 'characters', image_name)
    
    # Проверяем существование файла
    if os.path.exists(image_path):
        return image_path
    else:
        print(f"❌ Изображение не найдено: {image_path}")
        return None


def get_temperature_description(weather: dict) -> str:
    """
    Возвращает текстовое описание температурного режима для отладки
    """
    weighted_temp = calculate_weighted_temperature(weather)
    
    if weighted_temp >= 23:
        return f"жара ({weighted_temp:.1f}°C)"
    elif weighted_temp >= 18:
        return f"тепло ({weighted_temp:.1f}°C)"
    elif weighted_temp >= 10:
        return f"прохладно ({weighted_temp:.1f}°C)"
    elif weighted_temp >= 0:
        return f"холодно ({weighted_temp:.1f}°C)"
    elif weighted_temp >= -13:
        return f"мороз ({weighted_temp:.1f}°C)"
    else:
        return f"сильный мороз ({weighted_temp:.1f}°C)"