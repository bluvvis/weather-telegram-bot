"""
Логирование запросов городов пользователями
"""

import csv
import os
from datetime import datetime
from typing import Set


def normalize_city_name(city_name: str) -> str:
    """
    Нормализация названия города для предотвращения дублирования
    - Приведение к нижнему регистру
    - Удаление лишних пробелов
    """
    return city_name.strip().lower()


def get_csv_file_path() -> str:
    """Получить путь к CSV файлу"""
    current_dir = os.path.dirname(os.path.dirname(__file__))  # Выходим из bot/ в корень
    return os.path.join(current_dir, 'city_requests.csv')


def load_existing_cities() -> Set[str]:
    """Загружает список уже записанных городов для быстрой проверки"""
    cities = set()
    csv_path = get_csv_file_path()
    
    if os.path.exists(csv_path):
        try:
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                next(reader)  # Пропускаем заголовок
                for row in reader:
                    if row and len(row) > 0:
                        cities.add(row[0])  # Первая колонка - название города
        except Exception as e:
            print(f"❌ Ошибка загрузки городов: {e}")
    
    return cities


def log_city_request(city_name: str):
    """
    Логирует запрос города в CSV файл
    - Если город новый - добавляет новую строку
    - Если город уже есть - обновляет счетчик и последний запрос
    """
    normalized_city = normalize_city_name(city_name)
    csv_path = get_csv_file_path()
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Создаем файл с заголовками если его нет
    if not os.path.exists(csv_path):
        with open(csv_path, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['город', 'первый_запрос', 'количество_запросов', 'последний_запрос'])
    
    # Читаем существующие данные
    existing_data = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                existing_data[row['город']] = {
                    'первый_запрос': row['первый_запрос'],
                    'количество_запросов': int(row['количество_запросов']),
                    'последний_запрос': row['последний_запрос']
                }
    except Exception as e:
        print(f"❌ Ошибка чтения CSV: {e}")
        return
    
    # Обновляем данные
    if normalized_city in existing_data:
        # Город уже существует - увеличиваем счетчик
        existing_data[normalized_city]['количество_запросов'] += 1
        existing_data[normalized_city]['последний_запрос'] = current_time
        print(f"📊 Обновлен счетчик для города '{normalized_city}': {existing_data[normalized_city]['количество_запросов']} запросов")
    else:
        # Новый город
        existing_data[normalized_city] = {
            'первый_запрос': current_time,
            'количество_запросов': 1,
            'последний_запрос': current_time
        }
        print(f"🆕 Добавлен новый город в лог: '{normalized_city}'")
    
    # Записываем обновленные данные
    try:
        with open(csv_path, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['город', 'первый_запрос', 'количество_запросов', 'последний_запрос'])
            
            # Сортируем по количеству запросов (по убыванию)
            sorted_cities = sorted(existing_data.items(), 
                                 key=lambda x: x[1]['количество_запросов'], 
                                 reverse=True)
            
            for city, data in sorted_cities:
                writer.writerow([
                    city,
                    data['первый_запрос'],
                    data['количество_запросов'],
                    data['последний_запрос']
                ])
        
    except Exception as e:
        print(f"❌ Ошибка записи CSV: {e}")


def get_city_stats() -> dict:
    """Возвращает статистику по городам для отладки"""
    csv_path = get_csv_file_path()
    stats = {
        'total_cities': 0,
        'total_requests': 0,
        'top_cities': []
    }
    
    if not os.path.exists(csv_path):
        return stats
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            cities_data = []
            
            for row in reader:
                count = int(row['количество_запросов'])
                stats['total_requests'] += count
                cities_data.append((row['город'], count))
            
            stats['total_cities'] = len(cities_data)
            stats['top_cities'] = sorted(cities_data, key=lambda x: x[1], reverse=True)[:10]
            
    except Exception as e:
        print(f"❌ Ошибка получения статистики: {e}")
    
    return stats