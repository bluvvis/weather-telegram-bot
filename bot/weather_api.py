"""
Работа с API погоды
"""

import json
import socket
import urllib.request
from typing import Optional, Dict

from .config import WEATHER_API_TIMEOUT, DEFAULT_PRESSURE


def get_weather_conditions_emoji(code: int) -> tuple:
    """Возвращает условия погоды и эмодзи по WMO коду"""
    if code == 0:
        return "ясно", "☀️"
    elif code in [1, 2, 3]:
        return "переменная облачность", "⛅"
    elif code in [45, 48]:
        return "туман", "🌫️"
    elif code in [51, 53, 55]:
        return "морось", "🌦️"
    elif code in [61, 63, 65]:
        return "дождь", "🌧️"
    elif code in [71, 73, 75]:
        return "снег", "🌨️"
    elif code in [95, 96, 99]:
        return "гроза", "⛈️"
    else:
        return "переменная облачность", "🌤️"


def get_wind_emoji(wind_speed: float) -> str:
    """Возвращает эмодзи в зависимости от скорости ветра"""
    if wind_speed <= 1:
        return "🍃"  # Тихо
    elif wind_speed <= 3:
        return "🌬️"  # Легкий ветерок
    elif wind_speed <= 7:
        return "💨"  # Умеренный ветер
    elif wind_speed <= 12:
        return "🌪️"  # Сильный ветер
    else:
        return "🌊"  # Очень сильный ветер


def get_fallback_weather() -> Dict:
    """Резервные данные о погоде"""
    return {
        'morning': {'temp': 12, 'apparent': 11, 'conditions': 'переменная облачность', 'emoji': '🌤️'},
        'day': {'temp': 18, 'apparent': 17, 'conditions': 'ясно', 'emoji': '☀️'},
        'evening': {'temp': 15, 'apparent': 14, 'conditions': 'переменная облачность', 'emoji': '⛅'},
        'night': {'temp': 8, 'apparent': 7, 'conditions': 'ясно', 'emoji': '🌙'},
        'avg_temp': 13,
        'wind_speed': 3.0,
        'precipitation_probability': 10,
        'humidity': 60,
        'pressure': DEFAULT_PRESSURE
    }


def get_weather(latitude: float, longitude: float) -> Optional[Dict]:
    """Получение детальной погоды по времени суток через Open-Meteo API"""
    try:
        print(f"🌐 Запрос погоды для координат: {latitude}, {longitude}")
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly=temperature_2m,weathercode,windspeed_10m,relativehumidity_2m&timezone=auto&forecast_days=1"
        request = urllib.request.Request(url)
        
        print("📡 Отправляю запрос к Open-Meteo API...")
        with urllib.request.urlopen(request, timeout=WEATHER_API_TIMEOUT) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        print("✅ Получен ответ от API")
        if 'hourly' not in data:
            print("❌ Open-Meteo API не вернул hourly данные")
            return get_fallback_weather()
            
        hourly_data = data['hourly']
        if not hourly_data or len(hourly_data.get('temperature_2m', [])) < 24:
            print("❌ Недостаточно данных от API")
            return get_fallback_weather()
            
        temps = hourly_data['temperature_2m'][:24]
        codes = hourly_data['weathercode'][:24]
        wind_speeds = hourly_data['windspeed_10m'][:24]
        humidity = hourly_data['relativehumidity_2m'][:24]
        
        # Рассчитываем ощущаемую температуру упрощенно
        apparent_temps = [temp - (wind * 0.5) for temp, wind in zip(temps, wind_speeds)]
        
        # Разбиваем по времени суток (приблизительно)
        morning_temp = round(sum(temps[6:12]) / 6)    # 6-12 часов
        day_temp = round(sum(temps[12:18]) / 6)       # 12-18 часов  
        evening_temp = round(sum(temps[18:21]) / 3)   # 18-21 часов
        night_temp = round(sum(temps[21:24] + temps[0:6]) / 9)  # 21-6 часов
        
        # Ощущаемая температура
        morning_apparent = round(sum(apparent_temps[6:12]) / 6)
        day_apparent = round(sum(apparent_temps[12:18]) / 6)
        evening_apparent = round(sum(apparent_temps[18:21]) / 3)
        night_apparent = round(sum(apparent_temps[21:24] + apparent_temps[0:6]) / 9)
        
        # Средние значения за день
        avg_wind = round(sum(wind_speeds) / len(wind_speeds), 1)
        avg_humidity = round(sum(humidity) / len(humidity))
        # Примерная вероятность осадков на основе кодов погоды
        rain_codes = [61, 63, 65, 80, 81, 82, 95, 96, 99]
        precipitation_prob = sum(1 for code in codes if code in rain_codes) * 100 // len(codes)
        
        # Определяем преобладающие условия для каждого времени
        morning_code = max(set(codes[6:12]), key=codes[6:12].count)
        day_code = max(set(codes[12:18]), key=codes[12:18].count)
        evening_code = max(set(codes[18:21]), key=codes[18:21].count)
        night_code = max(set(codes[21:24] + codes[0:6]), key=(codes[21:24] + codes[0:6]).count)
        
        morning_cond, morning_emoji = get_weather_conditions_emoji(morning_code)
        day_cond, day_emoji = get_weather_conditions_emoji(day_code)
        evening_cond, evening_emoji = get_weather_conditions_emoji(evening_code)
        night_cond, night_emoji = get_weather_conditions_emoji(night_code)
        
        return {
            'morning': {'temp': morning_temp, 'apparent': morning_apparent, 'conditions': morning_cond, 'emoji': morning_emoji},
            'day': {'temp': day_temp, 'apparent': day_apparent, 'conditions': day_cond, 'emoji': day_emoji},
            'evening': {'temp': evening_temp, 'apparent': evening_apparent, 'conditions': evening_cond, 'emoji': evening_emoji},
            'night': {'temp': night_temp, 'apparent': night_apparent, 'conditions': night_cond, 'emoji': night_emoji},
            'avg_temp': round(sum(temps) / len(temps)),
            'wind_speed': avg_wind,
            'precipitation_probability': precipitation_prob,
            'humidity': avg_humidity,
            'pressure': DEFAULT_PRESSURE
        }
        
    except socket.timeout:
        print("❌ Таймаут при обращении к Open-Meteo API")
        return get_fallback_weather()
    except Exception as e:
        print(f"❌ Ошибка получения погоды: {e}")
        return get_fallback_weather()