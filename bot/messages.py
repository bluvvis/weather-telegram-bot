"""
Форматирование сообщений бота (DEPRECATED - использовать модули weather_advice и message_formatters)
"""

# Импортируем все функции из новых модулей для обратной совместимости
from .weather_advice import (
    get_daily_wishes,
    get_day_summary, 
    get_week_advice,
    get_day_name
)

from .message_formatters import (
    format_weather_message,
    format_tomorrow_weather_message,
    format_week_weather_message,
    format_short_weather_message
)