#!/usr/bin/env python3
"""
Утилита для просмотра статистики запросов городов
"""

import sys
import os

# Добавляем путь к модулям бота
sys.path.append(os.path.join(os.path.dirname(__file__), 'bot'))

from city_logger import get_city_stats
import csv


def show_city_stats():
    """Показывает статистику по запросам городов"""
    stats = get_city_stats()
    
    print("📊 Статистика запросов городов:")
    print(f"🏙️  Всего уникальных городов: {stats['total_cities']}")
    print(f"📈 Всего запросов: {stats['total_requests']}")
    print()
    
    if stats['top_cities']:
        print("🔥 Топ-10 самых популярных городов:")
        for i, (city, count) in enumerate(stats['top_cities'], 1):
            print(f"{i:2d}. {city.title():<20} - {count} запросов")
    else:
        print("📭 Пока нет данных о запросах")


def show_full_log():
    """Показывает полный лог с датами"""
    csv_path = os.path.join(os.path.dirname(__file__), 'city_requests.csv')
    
    if not os.path.exists(csv_path):
        print("📭 Файл логов не найден")
        return
    
    print("📋 Полный лог запросов городов:")
    print("-" * 80)
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                city = row['город'].title()
                first = row['первый_запрос']
                count = row['количество_запросов']
                last = row['последний_запрос']
                
                print(f"🏙️  {city:<20} | Запросов: {count:<3} | Первый: {first} | Последний: {last}")
                
    except Exception as e:
        print(f"❌ Ошибка чтения файла: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--full':
        show_full_log()
    else:
        show_city_stats()