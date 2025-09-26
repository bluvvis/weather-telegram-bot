"""
Форматирование сообщений бота
"""

import random
from typing import Dict


def get_daily_wishes():
    """Возвращает список коротких пожеланий"""
    wishes = [
        "Отличного настроения!",
        "Хорошего дня!", 
        "Солнечного настроения!",
        "Прекрасного дня!",
        "Отличного самочувствия!",
        "Легкого дня!",
        "Хорошей погоды!",
        "Прекрасного настроения!",
        "Удачного дня!",
        "Отличных эмоций!"
    ]
    return wishes


def get_day_summary(weather: Dict) -> str:
    """Краткое резюме дня"""
    avg_temp = weather['avg_temp']
    wind_speed = weather['wind_speed']
    precip_prob = weather['precipitation_probability']
    
    # Определяем характер температуры
    if avg_temp < 0:
        temp_desc = "морозный"
    elif avg_temp < 10:
        temp_desc = "прохладный"
    elif avg_temp < 20:
        temp_desc = "умеренный"
    elif avg_temp < 30:
        temp_desc = "теплый"
    else:
        temp_desc = "жаркий"
    
    # Определяем характер ветра
    if wind_speed > 10:
        wind_desc = " и очень ветреный"
    elif wind_speed > 5:
        wind_desc = " и ветреный"
    else:
        wind_desc = ""
    
    # Определяем осадки
    if precip_prob > 70:
        rain_desc = ", ожидаются осадки"
    elif precip_prob > 30:
        rain_desc = ", возможны осадки"
    else:
        rain_desc = ", без осадков"
    
    return f"День будет {temp_desc}{wind_desc}{rain_desc}."


def format_weather_message(location: str, weather: Dict, clothing: str) -> str:
    """Новый лаконичный формат сообщения о погоде"""
    
    # Выбираем случайное пожелание  
    wishes = get_daily_wishes()
    wish = random.choice(wishes)
    
    # Делаем первую букву города заглавной
    location_formatted = location.strip().title() if location else "Неизвестное место"
    
    # Получаем краткое резюме дня
    day_summary = get_day_summary(weather)
    
    return f"""🌤️ *Прогноз — {location_formatted}*

*Утро:* {weather['morning']['temp']}°C (ощущается как {weather['morning']['apparent']}°C) {weather['morning']['emoji']} — {weather['morning']['conditions']}
*День:* {weather['day']['temp']}°C (ощущается как {weather['day']['apparent']}°C) {weather['day']['emoji']} — {weather['day']['conditions']}
*Вечер:* {weather['evening']['temp']}°C {weather['evening']['emoji']} — {weather['evening']['conditions']}
*Ночь:* {weather['night']['temp']}°C {weather['night']['emoji']} — {weather['night']['conditions']}

🌧️ *Вероятность осадков:* {weather['precipitation_probability']}%
🌪️ *Ветер:* {weather['wind_speed']} м/с
📉 *Давление:* {weather['pressure']} мм рт. ст.

👔 *Что надеть:* {clothing}

✨ {day_summary} {wish}
[Команда Биг Ловели](https://t.me/link_blv) 🧡""".strip()