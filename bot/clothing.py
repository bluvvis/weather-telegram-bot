"""
Рекомендации по одежде на основе погодных условий
"""


def get_clothing_recommendation(temperature: float, wind_speed: float = 0, precipitation_prob: float = 0) -> str:
    """Краткие рекомендации по одежде"""
    
    # Основа по температуре
    if temperature < -10:
        base = "зимняя куртка + теплые ботинки"
    elif temperature < 0:
        base = "теплая куртка + зимние ботинки"
    elif temperature < 10:
        base = "куртка + полуботинки"
    elif temperature < 20:
        base = "легкая куртка + кроссовки"
    elif temperature < 25:
        base = "рубашка + кроссовки"
    else:
        base = "футболка + летняя обувь"
    
    # Добавки
    extras = []
    # Ветровка только при прохладной погоде и сильном ветре
    if wind_speed > 8 and temperature < 25:
        extras.append("ветровка")
    if precipitation_prob > 30:  # зонт нужен при вероятности дождя больше 30%
        extras.append("зонт")
    
    return base + (f" + {' + '.join(extras)}" if extras else "")