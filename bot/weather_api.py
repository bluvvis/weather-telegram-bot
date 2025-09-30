
"""
Работа с API погоды
"""

import json
import socket
import urllib.request
from typing import Optional, Dict

from config.config import WEATHER_API_TIMEOUT, DEFAULT_PRESSURE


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
        'pressure': 760.0  # Более реалистичное значение (среднее атмосферное давление)
    }


def get_weather(latitude: float, longitude: float, forecast_days: int = 1) -> Optional[Dict]:
    """Получение детальной погоды по времени суток через Open-Meteo API"""
    try:
        print(f"🌐 Запрос погоды для координат: {latitude}, {longitude} на {forecast_days} дней")
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly=temperature_2m,weathercode,windspeed_10m,relativehumidity_2m,surface_pressure&timezone=auto&forecast_days={forecast_days}"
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
        pressures = hourly_data.get('surface_pressure', [DEFAULT_PRESSURE / 0.750062] * 24)[:24]
        
        # Отладочная информация
        print(f"🔍 Типы данных: temps={type(temps[0]) if temps else None}, codes={type(codes[0]) if codes else None}")
        print(f"🔍 Первые 5 кодов погоды: {codes[:5]}")
        
        # Проверяем корректность данных
        for i, code in enumerate(codes):
            if not isinstance(code, (int, float)) or code is None:
                print(f"❌ Некорректный код погоды на позиции {i}: {code} (тип: {type(code)})")
                codes[i] = 0  # Заменяем на ясную погоду
                
        for i, temp in enumerate(temps):
            if not isinstance(temp, (int, float)) or temp is None:
                print(f"❌ Некорректная температура на позиции {i}: {temp}")
                temps[i] = 15  # Заменяем на умеренную температуру
                
        for i, wind in enumerate(wind_speeds):
            if not isinstance(wind, (int, float)) or wind is None:
                print(f"❌ Некорректная скорость ветра на позиции {i}: {wind}")
                wind_speeds[i] = 3.0  # Заменяем на умеренный ветер
                
        for i, hum in enumerate(humidity):
            if not isinstance(hum, (int, float)) or hum is None:
                print(f"❌ Некорректная влажность на позиции {i}: {hum}")
                humidity[i] = 60  # Заменяем на умеренную влажность
        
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
        # Вероятность осадков
        rain_codes = [61, 63, 65, 80, 81, 82, 95, 96, 99]
        precipitation_prob = sum(1 for code in codes if code in rain_codes) * 100 // len(codes) if codes else 0
        
        # Определяем преобладающие условия для каждого времени
        # Фильтруем None и нечисловые значения
        morning_codes = [c for c in codes[6:12] if c is not None and isinstance(c, (int, float))]
        day_codes = [c for c in codes[12:18] if c is not None and isinstance(c, (int, float))]
        evening_codes = [c for c in codes[18:21] if c is not None and isinstance(c, (int, float))]
        night_codes = [c for c in codes[21:24] + codes[0:6] if c is not None and isinstance(c, (int, float))]
        
        morning_code = max(set(morning_codes), key=lambda x: morning_codes.count(x)) if morning_codes else 0
        day_code = max(set(day_codes), key=lambda x: day_codes.count(x)) if day_codes else 0
        evening_code = max(set(evening_codes), key=lambda x: evening_codes.count(x)) if evening_codes else 0
        night_code = max(set(night_codes), key=lambda x: night_codes.count(x)) if night_codes else 0
        
        morning_cond, morning_emoji = get_weather_conditions_emoji(morning_code)
        day_cond, day_emoji = get_weather_conditions_emoji(day_code)
        evening_cond, evening_emoji = get_weather_conditions_emoji(evening_code)
        night_cond, night_emoji = get_weather_conditions_emoji(night_code)
        
        # Вычисляем среднюю температуру из температур времени суток
        avg_temp = round((morning_temp + day_temp + evening_temp + night_temp) / 4)
        
        # Вычисляем среднее давление и конвертируем в мм рт. ст. (из hPa)
        # 1 hPa = 0.750062 мм рт. ст.
        avg_pressure_hpa = sum(pressures) / len(pressures) if pressures else DEFAULT_PRESSURE / 0.750062
        avg_pressure_mmhg = round(avg_pressure_hpa * 0.750062, 1)
        
        return {
            'morning': {'temp': morning_temp, 'apparent': morning_apparent, 'conditions': morning_cond, 'emoji': morning_emoji},
            'day': {'temp': day_temp, 'apparent': day_apparent, 'conditions': day_cond, 'emoji': day_emoji},
            'evening': {'temp': evening_temp, 'apparent': evening_apparent, 'conditions': evening_cond, 'emoji': evening_emoji},
            'night': {'temp': night_temp, 'apparent': night_apparent, 'conditions': night_cond, 'emoji': night_emoji},
            'avg_temp': avg_temp,
            'wind_speed': avg_wind,
            'precipitation_probability': precipitation_prob,
            'humidity': avg_humidity,
            'pressure': avg_pressure_mmhg
        }
        
    except socket.timeout:
        print("❌ Таймаут при обращении к Open-Meteo API")
        return get_fallback_weather()
    except Exception as e:
        print(f"❌ Ошибка получения погоды: {e}")
        return get_fallback_weather()


def get_weather_for_period(latitude: float, longitude: float, period: str) -> Optional[Dict]:
    """
    Получение прогноза погоды на определенный период
    
    Args:
        latitude: Широта
        longitude: Долгота
        period: 'today', 'tomorrow', 'week'
        
    Returns:
        Словарь с данными погоды
    """
    if period == "today":
        return get_weather(latitude, longitude, 1)
    elif period == "tomorrow":
        # Получаем данные на 2 дня и берем второй день
        weather_data = get_weather_multi_day(latitude, longitude, 2)
        if weather_data and len(weather_data) >= 2:
            return weather_data[1]  # Второй день (завтра)
        return get_fallback_weather()
    elif period == "week":
        return get_weather_multi_day(latitude, longitude, 7)
    else:
        return get_weather(latitude, longitude, 1)


def get_weather_multi_day(latitude: float, longitude: float, days: int) -> Optional[list]:
    """
    Получение прогноза погоды на несколько дней
    
    Args:
        latitude: Широта
        longitude: Долгота  
        days: Количество дней (максимум 7)
        
    Returns:
        Список словарей с данными погоды по дням
    """
    try:
        days = min(days, 7)  # Ограничиваем максимум 7 днями
        print(f"🌐 Запрос многодневной погоды для координат: {latitude}, {longitude} на {days} дней")
        
        url = (f"https://api.open-meteo.com/v1/forecast?"
               f"latitude={latitude}&longitude={longitude}"
               f"&hourly=temperature_2m,weathercode,windspeed_10m,relativehumidity_2m,surface_pressure"
               f"&timezone=auto&forecast_days={days}")
        
        request = urllib.request.Request(url)
        
        print("📡 Отправляю запрос к Open-Meteo API...")
        with urllib.request.urlopen(request, timeout=WEATHER_API_TIMEOUT) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        print("✅ Получен ответ от API")
        
        if 'hourly' not in data:
            print("❌ Open-Meteo API не вернул hourly данные")
            return [get_fallback_weather() for _ in range(days)]
            
        hourly_data = data['hourly']
        expected_hours = days * 24
        
        if not hourly_data or len(hourly_data.get('temperature_2m', [])) < expected_hours:
            print("❌ Недостаточно данных от API")
            return [get_fallback_weather() for _ in range(days)]
            
        temps = hourly_data['temperature_2m']
        codes = hourly_data['weathercode']
        wind_speeds = hourly_data['windspeed_10m']
        humidity = hourly_data['relativehumidity_2m']
        pressures = hourly_data.get('surface_pressure', [])
        
        # Обработка данных по дням
        result = []
        
        for day in range(days):
            start_hour = day * 24
            end_hour = (day + 1) * 24
            
            if end_hour > len(temps):
                # Если данных недостаточно, используем fallback
                result.append(get_fallback_weather())
                continue
                
            day_temps = temps[start_hour:end_hour]
            day_codes = codes[start_hour:end_hour]
            day_wind_speeds = wind_speeds[start_hour:end_hour]
            day_humidity = humidity[start_hour:end_hour]
            # Получаем данные о давлении для дня
            if len(pressures) >= end_hour:
                day_pressures = pressures[start_hour:end_hour]
            else:
                # Если данных недостаточно, используем fallback значения
                day_pressures = [DEFAULT_PRESSURE / 0.750062] * 24
            
            # Рассчитываем ощущаемую температуру
            day_apparent_temps = [temp - (wind * 0.5) for temp, wind in zip(day_temps, day_wind_speeds)]
            
            # Разбиваем по времени суток
            morning_temp = round(sum(day_temps[6:12]) / 6)    # 6-12 часов
            day_temp = round(sum(day_temps[12:18]) / 6)       # 12-18 часов  
            evening_temp = round(sum(day_temps[18:21]) / 3)   # 18-21 часов
            night_temp = round(sum(day_temps[21:24] + day_temps[0:6]) / 9)  # 21-6 часов
            
            # Ощущаемая температура
            morning_apparent = round(sum(day_apparent_temps[6:12]) / 6)
            day_apparent = round(sum(day_apparent_temps[12:18]) / 6)
            evening_apparent = round(sum(day_apparent_temps[18:21]) / 3)
            night_apparent = round(sum(day_apparent_temps[21:24] + day_apparent_temps[0:6]) / 9)
            
            # Средние значения за день
            avg_wind = round(sum(day_wind_speeds) / len(day_wind_speeds), 1)
            avg_humidity = round(sum(day_humidity) / len(day_humidity))
            
            # Среднее давление за день (конвертируем из hPa в мм рт. ст.)
            avg_pressure_hpa = sum(day_pressures) / len(day_pressures) if day_pressures else DEFAULT_PRESSURE / 0.750062
            avg_pressure_mmhg = round(avg_pressure_hpa * 0.750062, 1)
            
            # Вероятность осадков
            rain_codes = [61, 63, 65, 80, 81, 82, 95, 96, 99]
            precipitation_prob = sum(1 for code in day_codes if code in rain_codes) * 100 // len(day_codes) if day_codes else 0
            
            # Преобладающие условия для каждого времени
            # Фильтруем None и нечисловые значения
            morning_codes = [c for c in day_codes[6:12] if c is not None and isinstance(c, (int, float))]
            day_codes_filtered = [c for c in day_codes[12:18] if c is not None and isinstance(c, (int, float))]
            evening_codes = [c for c in day_codes[18:21] if c is not None and isinstance(c, (int, float))]
            night_codes = [c for c in day_codes[21:24] + day_codes[0:6] if c is not None and isinstance(c, (int, float))]
            
            morning_code = max(set(morning_codes), key=lambda x: morning_codes.count(x)) if morning_codes else 0
            day_code = max(set(day_codes_filtered), key=lambda x: day_codes_filtered.count(x)) if day_codes_filtered else 0
            evening_code = max(set(evening_codes), key=lambda x: evening_codes.count(x)) if evening_codes else 0
            night_code = max(set(night_codes), key=lambda x: night_codes.count(x)) if night_codes else 0
            
            morning_cond, morning_emoji = get_weather_conditions_emoji(morning_code)
            day_cond, day_emoji = get_weather_conditions_emoji(day_code)
            evening_cond, evening_emoji = get_weather_conditions_emoji(evening_code)
            night_cond, night_emoji = get_weather_conditions_emoji(night_code)
            
            day_weather = {
                'day_number': day + 1,
                'morning': {'temp': morning_temp, 'apparent': morning_apparent, 'conditions': morning_cond, 'emoji': morning_emoji},
                'day': {'temp': day_temp, 'apparent': day_apparent, 'conditions': day_cond, 'emoji': day_emoji},
                'evening': {'temp': evening_temp, 'apparent': evening_apparent, 'conditions': evening_cond, 'emoji': evening_emoji},
                'night': {'temp': night_temp, 'apparent': night_apparent, 'conditions': night_cond, 'emoji': night_emoji},
                'avg_temp': round(sum(day_temps) / len(day_temps)),
                'wind_speed': avg_wind,
                'precipitation_probability': precipitation_prob,
                'humidity': avg_humidity,
                'pressure': avg_pressure_mmhg
            }
            
            result.append(day_weather)
            
        return result
        
    except socket.timeout:
        print("❌ Таймаут при обращении к Open-Meteo API")
        return [get_fallback_weather() for _ in range(days)]
    except Exception as e:
        print(f"❌ Ошибка получения многодневной погоды: {e}")
        return [get_fallback_weather() for _ in range(days)]