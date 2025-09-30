"""
Форматирование погодных сообщений для бота
"""

import random
from typing import Dict
from .city_utils import normalize_city_name_for_display
from .weather_advice import get_daily_wishes, get_day_summary, get_week_advice, get_day_name


def format_weather_message(location: str, weather: Dict, clothing: str) -> str:
    """Новый лаконичный формат сообщения о погоде"""
    
    # Выбираем случайное пожелание  
    wishes = get_daily_wishes()
    wish = random.choice(wishes)
    
    # Нормализуем название города для отображения
    location_formatted = normalize_city_name_for_display(location)
    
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


def format_tomorrow_weather_message(location: str, weather: Dict, clothing: str) -> str:
    """Форматирование прогноза на завтра"""
    location_formatted = normalize_city_name_for_display(location)
    
    # Получаем краткое резюме дня
    day_summary = get_day_summary(weather)
    
    return f"""🌅 *Прогноз на завтра — {location_formatted}*

*Утром:* {weather['morning']['temp']}°C (ощущается как {weather['morning']['apparent']}°C) {weather['morning']['emoji']} — {weather['morning']['conditions']}
*Днем:* {weather['day']['temp']}°C (ощущается как {weather['day']['apparent']}°C) {weather['day']['emoji']} — {weather['day']['conditions']}
*Вечером:* {weather['evening']['temp']}°C (ощущается как {weather['evening']['apparent']}°C) {weather['evening']['emoji']} — {weather['evening']['conditions']}
*Ночью:* {weather['night']['temp']}°C (ощущается как {weather['night']['apparent']}°C) {weather['night']['emoji']} — {weather['night']['conditions']}

🌧️ *Вероятность осадков:* {weather['precipitation_probability']}%
🌪️ *Ветер:* {weather['wind_speed']} м/с
📉 *Давление:* {weather['pressure']} мм рт. ст.

👔 *Что надеть:* {clothing}

✨ {day_summary}

[Команда Биг Ловели](https://t.me/link_blv) 🧡""".strip()


def format_week_weather_message(location: str, week_weather: list) -> str:
    """Форматирование прогноза на неделю"""
    location_formatted = normalize_city_name_for_display(location)
    
    message_lines = [f"📅 *Прогноз на неделю — {location_formatted}*\n"]
    
    for i, day_weather in enumerate(week_weather[:7]):  # Ограничиваем 7 днями
        day_name = get_day_name(i + 1)
        
        # Находим минимальную и максимальную температуру дня
        temps = []
        for period in ['morning', 'day', 'evening', 'night']:
            if period in day_weather:
                if isinstance(day_weather[period], dict):
                    temp = day_weather[period].get('temp')
                else:
                    temp = day_weather[period]
                if isinstance(temp, (int, float)):
                    temps.append(temp)
        
        if temps:
            min_temp = min(temps)
            max_temp = max(temps)
        else:
            min_temp = max_temp = day_weather.get('avg_temp', 0)
        
        # Выбираем наиболее характерный эмодзи дня (обычно дневная погода)
        if isinstance(day_weather.get('day'), dict):
            day_emoji = day_weather['day'].get('emoji', '🌤️')
        else:
            day_emoji = '🌤️'
        
        # Краткое описание
        precip = day_weather.get('precipitation_probability', 0)
        wind = day_weather.get('wind_speed', 0)
        
        # Формируем строку дня
        line = f"*{day_name}:* {min_temp}°...{max_temp}°C {day_emoji}"
        
        # Добавляем дополнительные иконки
        additional_icons = []
        
        if precip > 50:
            additional_icons.append("🌧️")
        elif precip > 20:
            additional_icons.append("🌦️")
            
        if wind > 7:
            additional_icons.append("💨")
        
        if additional_icons:
            line += " " + "".join(additional_icons)
        
        # Добавляем процент осадков если есть
        if precip > 0:
            line += f" ({precip}%)"
            
        message_lines.append(line)
    
    # Добавляем умный совет на неделю
    weekly_advice = get_week_advice(week_weather)
    message_lines.append(f"\n{weekly_advice}")
    
    message_lines.append("\n[Команда Биг Ловели](https://t.me/link_blv) 🧡")
    
    return "\n".join(message_lines)


def format_short_weather_message(location: str, weather: Dict) -> str:
    """Краткий формат прогноза для кнопок быстрого доступа"""
    location_formatted = normalize_city_name_for_display(location)
    
    day_temp = weather['day']['temp']
    day_emoji = weather['day']['emoji']
    precip = weather['precipitation_probability']
    
    precip_text = ""
    if precip > 50:
        precip_text = f" 🌧️ {precip}%"
    elif precip > 20:
        precip_text = f" 🌦️ {precip}%"
    
    return f"🌤️ *{location_formatted}*: {day_temp}°C {day_emoji}{precip_text}"