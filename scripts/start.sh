#!/bin/bash

# Простой скрипт запуска Weather Telegram Bot

echo "🌤️ Запуск Weather Telegram Bot"
echo "🔧 Проверяем Python..."

if command -v python3 &> /dev/null; then
    echo "✅ Python3 найден"
    python3 main.py
else
    echo "❌ Python3 не найден! Установите Python 3.7+"
fi
