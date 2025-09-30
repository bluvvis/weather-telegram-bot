"""
Геокодирование и работа с координатами
"""

import json
import urllib.request
import urllib.parse
from typing import Optional

from config.config import GEOCODING_TIMEOUT


def get_city_coordinates(city_name: str) -> Optional[tuple]:
    """Получение координат города по названию"""
    try:
        print(f"🌍 Ищу координаты для города: {city_name}")
        # Кодируем название города для URL
        encoded_city = urllib.parse.quote(city_name)
        url = f"https://nominatim.openstreetmap.org/search?format=json&q={encoded_city}&limit=1&accept-language=ru"
        
        print("📡 Отправляю запрос к Nominatim...")
        request = urllib.request.Request(url)
        request.add_header('User-Agent', 'WeatherBot/1.0')
        
        with urllib.request.urlopen(request, timeout=GEOCODING_TIMEOUT) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        print(f"✅ Получен ответ от Nominatim: {len(data)} результатов")
        if data and len(data) > 0:
            result = data[0]
            latitude = float(result['lat'])
            longitude = float(result['lon'])
            print(f"📍 Найдены координаты: {latitude}, {longitude}")
            return (latitude, longitude)
        
        print("❌ Город не найден")
        return None
        
    except Exception as e:
        print(f"Ошибка геокодирования города: {e}")
        return None


def get_location_name(latitude: float, longitude: float) -> str:
    """Получение названия населенного пункта по координатам"""
    try:
        # Используем Nominatim для обратного геокодирования
        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={latitude}&lon={longitude}&accept-language=ru"
        
        request = urllib.request.Request(url)
        request.add_header('User-Agent', 'WeatherBot/1.0')
        
        with urllib.request.urlopen(request, timeout=GEOCODING_TIMEOUT) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        if 'display_name' in data:
            # Извлекаем город из полного адреса
            address = data.get('address', {})
            city = address.get('city') or address.get('town') or address.get('village') or address.get('hamlet')
            if city:
                return city
            else:
                # Берем первую часть display_name
                return data['display_name'].split(',')[0]
        
        return f"Координаты: {latitude:.2f}, {longitude:.2f}"
        
    except Exception as e:
        print(f"Ошибка геокодирования: {e}")
        return f"Координаты: {latitude:.2f}, {longitude:.2f}"