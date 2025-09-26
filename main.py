#!/usr/bin/env python3
"""
Weather Telegram Bot - Главный модуль
Российский телеграм-бот для прогноза погоды с рекомендациями по одежде
"""

import sys
import time

from bot.config import BOT_TOKEN
from bot.telegram_api import make_request, get_updates
from bot.handlers import process_update


def main():
    """Главная функция бота"""
    print("🚀 Запуск Weather Telegram Bot v1.0...")
    print(f"🔑 Используется токен: {BOT_TOKEN[:10]}...")
    
    # Проверим соединение с API
    test_result = make_request('getMe', use_get=True)
    if test_result and test_result.get('ok'):
        bot_info = test_result.get('result', {})
        print(f"✅ Подключение к API успешно! Бот: {bot_info.get('first_name', 'Unknown')}")
    else:
        print("❌ Не удалось подключиться к Telegram API")
        return
    
    offset = 0
    
    try:
        while True:
            print(f"📡 Запрос обновлений с offset: {offset}")
            # Получаем обновления
            updates = get_updates(offset)
            
            if not updates or not updates.get('ok'):
                print("❌ Не удалось получить обновления")
                time.sleep(3)
                continue
                
            result = updates.get('result', [])
            if result:
                print(f"📨 Получено обновлений: {len(result)}")
                    
                # Обрабатываем каждое обновление
                for update in result:
                    update_id = update.get('update_id')
                    print(f"🔄 Обработка обновления ID: {update_id}")
                    try:
                        process_update(update)
                    except Exception as e:
                        print(f"❌ Ошибка обработки обновления: {e}")
                    finally:
                        # ВСЕГДА обновляем offset, даже при ошибке
                        offset = update_id + 1
            else:
                # Нет новых обновлений, короткая пауза
                time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n👋 Получен сигнал остановки (Ctrl+C)")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()