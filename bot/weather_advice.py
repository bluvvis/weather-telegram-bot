"""
Генерация советов и вспомогательных данных для погодных сообщений
"""

import random
from typing import Dict, List
import datetime


def get_daily_wishes() -> List[str]:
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


def get_week_advice(week_weather: list) -> str:
    """Генерирует умный совет на основе недельного прогноза с учетом всех факторов"""
    
    # Анализ данных
    rain_days = 0
    light_rain_days = 0
    windy_days = 0
    sunny_days = 0
    avg_temps = []
    total_wind = 0
    min_temp_week = float('inf')
    max_temp_week = float('-inf')
    
    for day_weather in week_weather[:7]:
        precip = day_weather.get('precipitation_probability', 0)
        wind = day_weather.get('wind_speed', 0)
        
        # Подсчет дождливых дней
        if precip >= 50:
            rain_days += 1
        elif precip >= 20:
            light_rain_days += 1
            
        # Подсчет ветреных дней
        if wind > 7:
            windy_days += 1
        total_wind += wind
            
        # Подсчет солнечных дней (по эмодзи дня)
        day_emoji = day_weather.get('day', {}).get('emoji', '')
        if day_emoji in ['☀️', '🌞']:
            sunny_days += 1
            
        # Средняя температура дня и диапазон температур
        temps = []
        for period in ['morning', 'day', 'evening', 'night']:
            if period in day_weather and isinstance(day_weather[period], dict):
                temp = day_weather[period].get('temp', 0)
                temps.append(temp)
                min_temp_week = min(min_temp_week, temp)
                max_temp_week = max(max_temp_week, temp)
        
        if temps:
            avg_temps.append(sum(temps) / len(temps))
    
    # Определение характеристик недели
    avg_temp_week = sum(avg_temps) / len(avg_temps) if avg_temps else 0
    temp_range = max_temp_week - min_temp_week
    avg_wind = total_wind / len(week_weather) if week_weather else 0
    
    # Определение тренда температуры
    temp_trend = 0
    if len(avg_temps) >= 2:
        temp_trend = avg_temps[-1] - avg_temps[0]
    
    # Умная логика выбора совета с учетом всех факторов
    
    # 1. Дождливая неделя (приоритет - осадки)
    if rain_days >= 3:
        return "🌦️ Неделя будет дождливой — лучше держать зонт под рукой."
    
    # 2. Жаркая и ветреная неделя
    elif avg_temp_week >= 28 and (windy_days >= 3 or avg_wind > 7):
        return "🌬️ Жарко и ветреная неделя — легкая одежда и защита от солнца."
    
    # 3. Прохладная и ветреная неделя
    elif avg_temp_week < 15 and (windy_days >= 3 or avg_wind > 7):
        return "🧥 Прохладно и ветрено — ветрозащитная куртка будет кстати."
    
    # 4. Просто ветреная неделя (умеренная температура)
    elif windy_days >= 3 or avg_wind > 7:
        return "💨 Ветреная неделя — выбирайте одежду по погоде, но учитывайте ветер."
    
    # 5. Очень жаркая неделя
    elif avg_temp_week >= 30:
        return "🔥 Жаркая неделя — больше воды, меньше активности в полдень."
    
    # 6. Солнечная теплая неделя
    elif sunny_days >= 4 and avg_temp_week >= 20:
        return "☀️ Солнечная и теплая неделя — отличное время для прогулок!"
    
    # 7. Солнечная прохладная неделя
    elif sunny_days >= 4 and avg_temp_week < 20:
        return "🌞 Солнечно, но прохладно — легкая куртка на вечер пригодится."
    
    # 8. Резкое потепление
    elif temp_trend >= 5:
        return "📈 К концу недели заметно потеплеет — готовьте летние вещи."
    
    # 9. Резкое похолодание
    elif temp_trend <= -5:
        return "📉 К концу недели похолодает — не убирайте теплые вещи далеко."
    
    # 10. Умеренное потепление
    elif temp_trend >= 3:
        return "🌡️ Температура постепенно повышается к выходным."
    
    # 11. Переменчивая погода с осадками
    elif light_rain_days >= 3:
        return "🌈 Погода переменчива — универсальная одежда и зонт не помешают."
    
    # 12. Большие перепады температуры
    elif temp_range > 15:
        return "🌤️ Большие перепады температур — одевайтесь слоями."
    
    # 13. Стабильная теплая погода
    elif avg_temp_week >= 22 and temp_range < 8:
        return "👕 Стабильная теплая погода — легкая повседневная одежда."
    
    # 14. Стабильная прохладная погода
    elif avg_temp_week < 15 and temp_range < 8:
        return "🧣 Стабильно прохладно — слой одежды будет кстати."
    
    # 15. Комфортная умеренная неделя
    elif 15 <= avg_temp_week < 25 and temp_range < 10:
        return "🌿 Комфортная неделя для активностей на свежем воздухе."
    
    # 16. Дефолт для неопределенных случаев
    else:
        return "👟 Следите за прогнозом — погода может преподнести сюрпризы."


def get_day_name(day_number: int) -> str:
    """Возвращает название дня с учетом реальных дней недели"""
    if day_number == 1:
        return "Сегодня"
    elif day_number == 2:
        return "Завтра"
    else:
        # Вычисляем реальный день недели
        today = datetime.date.today()
        target_date = today + datetime.timedelta(days=day_number - 1)
        
        # Русские названия дней недели (сокращенные)
        weekdays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        return weekdays[target_date.weekday()]