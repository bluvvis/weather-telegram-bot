"""
Конфигурация бота
"""

# Telegram Bot Configuration
BOT_TOKEN = "8451832350:AAH93DtUaXBQI8PDls-5LxKxQb7WwnemfWg"
TELEGRAM_API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Weather API Configuration
WEATHER_API_TIMEOUT = 8
GEOCODING_TIMEOUT = 8

# Bot Settings
REQUEST_TIMEOUT = 15
POLL_TIMEOUT = 10

# Fallback pressure value
DEFAULT_PRESSURE = 745.0