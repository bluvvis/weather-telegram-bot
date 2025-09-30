"""
Модуль для создания графиков прогноза погоды в стиле Apple
"""

import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap
from datetime import datetime, timedelta
import seaborn as sns
from typing import List, Optional, Dict
import random
import os
import numpy as np
from PIL import Image
import matplotlib.image as mpimg

# Настройка matplotlib для стиля Apple
plt.rcParams['font.family'] = ['SF Pro Display', 'Inter', 'Helvetica Neue', 'Arial', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 11
plt.rcParams['font.weight'] = '400'


def get_weather_icon_path(weather_code: int) -> str:
    """Возвращает путь к PNG иконке погоды на основе кода погоды WMO"""
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'weather_icons')
    
    # Коды WMO для определения условий погоды
    if weather_code in [0, 1]:  # Ясно и преимущественно ясно
        return os.path.join(assets_dir, 'sun.png')
    elif weather_code in [2]:  # Частичная облачность
        return os.path.join(assets_dir, 'partly_cloudy.png')
    elif weather_code in [3]:  # Пасмурно
        return os.path.join(assets_dir, 'cloud.png')
    elif weather_code in [45, 48]:  # Туман
        return os.path.join(assets_dir, 'cloud.png')
    elif weather_code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99]:  # Дождь (включая сильный) и грозы
        return os.path.join(assets_dir, 'rain.png')
    elif weather_code in [71, 73, 75, 85, 86]:  # Только реальный снег
        return os.path.join(assets_dir, 'snow.png')
    else:
        # По умолчанию - частичная облачность
        return os.path.join(assets_dir, 'partly_cloudy.png')


def load_weather_icon(weather_code: int, size: float = 0.08) -> Optional[np.ndarray]:
    """Загружает PNG иконку погоды по коду WMO"""
    icon_path = get_weather_icon_path(weather_code)
    
    if os.path.exists(icon_path):
        try:
            img = mpimg.imread(icon_path)
            return img
        except Exception as e:
            print(f"⚠️ Ошибка загрузки иконки {icon_path}: {e}")
    
    return None


def load_custom_background() -> Optional[np.ndarray]:
    """Загружает кастомный PNG фон"""
    bg_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'backgrounds', 'gradient_bg.png')
    
    if os.path.exists(bg_path):
        try:
            img = mpimg.imread(bg_path)
            return img
        except Exception as e:
            print(f"⚠️ Ошибка загрузки фона {bg_path}: {e}")
    
    return None


def apply_custom_background_cover(fig, ax, bg_image: np.ndarray, alpha: float = 0.7):
    """
    Применяет кастомный фон так, чтобы он заполнял всю область графика
    """
    # Получаем реальные границы графика
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    
    # Метод: Использование ax.imshow с правильными extent
    ax.imshow(bg_image, 
             aspect='auto',
             extent=[xlim[0], xlim[1], ylim[0], ylim[1]], 
             zorder=0,
             alpha=alpha,
             interpolation='bilinear')
    
    print(f"🎨 Фон применен методом ax.imshow: область {xlim[0]:.1f}-{xlim[1]:.1f} x {ylim[0]:.1f}-{ylim[1]:.1f}")


def stretch_icon_for_horizontal(icon_size: float, orientation: str, aspect_ratio: float = 12.0) -> tuple:
    """
    Рассчитывает размеры иконки для разных ориентаций
    
    Для горизонтальных графиков растягиваем иконки по вертикали,
    чтобы они выглядели как оригинал
    """
    if orientation == "horizontal":
        # Горизонтальный график: растягиваем по вертикали
        icon_width = icon_size
        icon_height = icon_size * aspect_ratio  # Растяжение по вертикали
        return icon_width, icon_height
    else:
        # Вертикальный график: квадратные иконки
        icon_width = icon_size
        icon_height = icon_size
        return icon_width, icon_height


def create_simple_week_chart(
    days: List[str], 
    temps: List[int], 
    weather_codes: List[int], 
    city_name: Optional[str] = None, 
    filename: str = "week_forecast_simple",
    orientation: str = "horizontal"
) -> str:
    """Создает график прогноза погоды на неделю (7 дней)"""
    
    # Проверяем что дней ровно 7
    if len(days) != 7 or len(temps) != 7 or len(weather_codes) != 7:
        print(f"⚠️ Предупреждение: Неделя должна содержать 7 дней. Получено: {len(days)} дней")
        # Дополняем до 7 или обрезаем
        default_days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
        days = days[:7] if len(days) >= 7 else days + default_days[len(days):7]
        temps = temps[:7] if len(temps) >= 7 else temps + [0] * (7 - len(temps))
        weather_codes = weather_codes[:7] if len(weather_codes) >= 7 else weather_codes + [1] * (7 - len(weather_codes))
    
    # Настройка стиля seaborn без сетки
    sns.set_style("white")
    
    # Создание фигуры
    if orientation == "vertical":
        fig_width = 8
        fig_height = 12
    else:  # horizontal
        fig_width = 16
        fig_height = 9
    
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.set_facecolor('white')
    
    # Позиции по X
    x_positions = list(range(len(days)))
    
    # Создаем плавную кривую с помощью сплайн-интерполяции
    from scipy.interpolate import make_interp_spline
    
    # Увеличиваем количество точек для плавности
    x_smooth = np.linspace(0, len(days) - 1, 300)
    
    # Создаем сплайн для плавной кривой
    spline = make_interp_spline(x_positions, temps, k=3)  # k=3 - кубический сплайн
    temps_smooth = spline(x_smooth)
    
    # БЕЛАЯ плавная линия температуры
    line = ax.plot(x_smooth, temps_smooth, 
                  linewidth=5.0,
                  alpha=0.9, 
                  zorder=5,
                  color='white')  # БЕЛЫЙ ЦВЕТ
    
    # БЕЛЫЕ точки на исходных позициях
    ax.scatter(x_positions, temps,
               s=144,  # размер точек (12^2)
               color='white',
               edgecolor='white',
               linewidth=3,
               zorder=6,
               alpha=0.9)
    
    # БЕЛАЯ заливка до минимальной температуры (чтобы не перекрывать дни недели)
    min_temp = min(temps)
    ax.fill_between(x_smooth, temps_smooth, min_temp, alpha=0.2, color='white', zorder=3)
    
    # БЕЛЫЕ температуры над точками (фиксированный отступ)
    for i, (x, temp) in enumerate(zip(x_positions, temps)):
        ax.text(x, temp + 3, f'{temp}°',  # Фиксированный отступ +3 градуса
               ha='center', va='bottom', fontsize=34, fontweight='700',
               color='white', zorder=6)  # БЕЛЫЙ ТЕКСТ
        
    # PNG иконки выше температуры (фиксированные отступы)
    base_icon_size = 0.35
    icon_offset = 10  # Фиксированный отступ 8 градусов
    
    for i, (x, temp, weather_code) in enumerate(zip(x_positions, temps, weather_codes)):
        icon = load_weather_icon(weather_code)
        if icon is not None:
            icon_y = temp + icon_offset
            
            # Получаем правильные размеры для ориентации
            icon_width, icon_height = stretch_icon_for_horizontal(base_icon_size, orientation)
            
            # Отображаем иконку с правильными размерами
            ax.imshow(icon, extent=[x - icon_width/2, x + icon_width/2, 
                                   icon_y - icon_height/2, icon_y + icon_height/2],
                     zorder=10, aspect='auto')
            
            print(f"🎆 Иконка растянутая по вертикали: {temp}° (код: {weather_code}, размер: {icon_width:.2f}x{icon_height:.2f})")
    
    # БЕЛЫЕ жирные подписи дней недели (фиксированная позиция)
    for i, (x, day) in enumerate(zip(x_positions, days)):
        ax.text(x, min(temps) - 12, day,  # Фиксированный отступ -12 градусов от минимальной температуры
               ha='center', va='top', fontsize=26, fontweight='700',
               color='white', zorder=6)  # БЕЛЫЙ ЦВЕТ как у температуры
    
    # Настройка осей
    ax.set_xticks(x_positions)
    ax.set_xticklabels([])
    ax.set_ylabel('')
    
    # Убираем границы и сетку
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.grid(False)  # БЕЗ СЕТКИ
    ax.tick_params(left=False, bottom=False)
    ax.set_yticklabels([])
    
    # Фиксированные границы графика для стабильных размеров
    # Определяем фиксированный диапазон температур для стабильности
    temp_min = min(temps)
    temp_max = max(temps)
    temp_center = (temp_min + temp_max) / 2
    
    # Фиксированный диапазон ±25° от центра (минимум ±15°)
    fixed_range = max(25, (temp_max - temp_min) / 2 + 10)
    
    ax.set_ylim(temp_center - fixed_range, temp_center + fixed_range)
    ax.set_xlim(-0.3, len(days) - 0.7)
    
    # Принудительно разрешаем растягивание изображений
    ax.set_aspect('auto')
    
    # Применяем кастомный фон БЕЗ ПРОЗРАЧНОСТИ
    custom_bg = load_custom_background()
    if custom_bg is not None:
        apply_custom_background_cover(fig, ax, custom_bg, alpha=1.0)  # ПОЛНАЯ НЕПРОЗРАЧНОСТЬ
        print(f"🎨 Применен кастомный фон ({orientation}) с полным покрытием")
    
    # Отступы
    plt.tight_layout()
    plt.subplots_adjust(top=0.95, bottom=0.05, left=0.05, right=0.95)
    
    # Сохранение
    images_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images')
    os.makedirs(images_dir, exist_ok=True)
    
    random_id = random.randint(1000, 9999)
    filepath = os.path.join(images_dir, f'{filename}_{random_id}.png')
    
    plt.savefig(filepath, 
                dpi=300, 
                bbox_inches='tight',
                facecolor='white',
                edgecolor='none',
                pad_inches=0.02)
    
    plt.close()
    
    print(f"📊 Компактный график сохранен: {filepath}")
    return filepath


def cleanup_old_charts(max_age_hours: int = 24):
    """
    Удаляет старые графики из папки images
    """
    import time
    
    images_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images')
    
    if not os.path.exists(images_dir):
        return
    
    current_time = time.time()
    deleted_count = 0
    
    for filename in os.listdir(images_dir):
        if filename.endswith('.png'):
            filepath = os.path.join(images_dir, filename)
            file_age = current_time - os.path.getmtime(filepath)
            
            # Если файл старше max_age_hours часов, удаляем
            if file_age > max_age_hours * 3600:
                try:
                    os.remove(filepath)
                    deleted_count += 1
                    print(f"🗑️ Удален старый график: {filename}")
                except Exception as e:
                    print(f"⚠️ Не удалось удалить {filename}: {e}")
    
    if deleted_count > 0:
        print(f"✅ Очистка завершена: удалено {deleted_count} старых графиков")
    else:
        print("✅ Старые графики не найдены")