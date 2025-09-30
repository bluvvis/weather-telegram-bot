"""
Модуль для управления пользовательскими данными.
Хранит избранные города и историю запросов каждого пользователя.
"""

import json
import os
from typing import Dict, List, Optional, Set
from datetime import datetime


class UserDataManager:
    """Менеджер пользовательских данных"""
    
    def __init__(self, data_file: str = "user_data.json"):
        self.data_file = data_file
        self.data = self._load_data()
    
    def _load_data(self) -> Dict:
        """Загружает данные из файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Ошибка загрузки данных пользователей: {e}")
                return {}
        return {}
    
    def _save_data(self):
        """Сохраняет данные в файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных пользователей: {e}")
    
    def _ensure_user(self, user_id: str):
        """Создает запись пользователя, если она не существует"""
        if user_id not in self.data:
            self.data[user_id] = {
                "favorites": [],  # Избранные города
                "recent": [],     # Последние города
                "last_city": None,  # Последний выбранный город
                "first_seen": datetime.now().isoformat(),
                "last_active": datetime.now().isoformat()
            }
    
    def add_favorite(self, user_id: str, city: str) -> bool:
        """
        Добавляет город в избранное
        
        Args:
            user_id: ID пользователя
            city: Название города
            
        Returns:
            True если город добавлен, False если уже есть в избранном
        """
        user_id = str(user_id)
        self._ensure_user(user_id)
        
        # Нормализация названия города
        city_normalized = city.lower().strip()
        
        # Проверяем, нет ли уже такого города в избранном
        favorites_normalized = [fav.lower() for fav in self.data[user_id]["favorites"]]
        if city_normalized in favorites_normalized:
            return False
        
        self.data[user_id]["favorites"].append(city)
        self.data[user_id]["last_active"] = datetime.now().isoformat()
        
        # Ограничиваем количество избранных городов (максимум 10)
        if len(self.data[user_id]["favorites"]) > 10:
            self.data[user_id]["favorites"].pop(0)
        
        self._save_data()
        return True
    
    def remove_favorite(self, user_id: str, city: str) -> bool:
        """
        Удаляет город из избранного
        
        Args:
            user_id: ID пользователя
            city: Название города
            
        Returns:
            True если город удален, False если не найден
        """
        user_id = str(user_id)
        self._ensure_user(user_id)
        
        # Нормализация названия города
        city_normalized = city.lower().strip()
        
        # Ищем город в избранном
        favorites = self.data[user_id]["favorites"]
        for i, fav in enumerate(favorites):
            if fav.lower() == city_normalized:
                favorites.pop(i)
                self.data[user_id]["last_active"] = datetime.now().isoformat()
                self._save_data()
                return True
        
        return False
    
    def get_favorites(self, user_id: str) -> List[str]:
        """Возвращает список избранных городов пользователя"""
        user_id = str(user_id)
        self._ensure_user(user_id)
        return self.data[user_id]["favorites"].copy()
    
    def add_to_recent(self, user_id: str, city: str):
        """
        Добавляет город в список недавних
        
        Args:
            user_id: ID пользователя
            city: Название города
        """
        user_id = str(user_id)
        self._ensure_user(user_id)
        
        # Нормализация названия города
        city_normalized = city.lower().strip()
        recent = self.data[user_id]["recent"]
        
        # Удаляем город из списка, если он уже есть
        recent = [r for r in recent if r.lower() != city_normalized]
        
        # Добавляем в начало списка
        recent.insert(0, city)
        
        # Ограничиваем список 5 городами
        self.data[user_id]["recent"] = recent[:5]
        self.data[user_id]["last_city"] = city
        self.data[user_id]["last_active"] = datetime.now().isoformat()
        
        self._save_data()
    
    def get_recent(self, user_id: str, limit: int = 3) -> List[str]:
        """
        Возвращает список недавних городов пользователя
        
        Args:
            user_id: ID пользователя
            limit: Максимальное количество городов
            
        Returns:
            Список недавних городов
        """
        user_id = str(user_id)
        self._ensure_user(user_id)
        return self.data[user_id]["recent"][:limit]
    
    def get_last_city(self, user_id: str) -> Optional[str]:
        """Возвращает последний выбранный город пользователя"""
        user_id = str(user_id)
        self._ensure_user(user_id)
        return self.data[user_id].get("last_city")
    
    def is_favorite(self, user_id: str, city: str) -> bool:
        """Проверяет, является ли город избранным для пользователя"""
        user_id = str(user_id)
        self._ensure_user(user_id)
        
        city_normalized = city.lower().strip()
        favorites_normalized = [fav.lower() for fav in self.data[user_id]["favorites"]]
        
        return city_normalized in favorites_normalized
    
    def get_user_stats(self, user_id: str) -> Dict:
        """Возвращает статистику пользователя"""
        user_id = str(user_id)
        self._ensure_user(user_id)
        
        user_data = self.data[user_id]
        return {
            "favorites_count": len(user_data["favorites"]),
            "recent_count": len(user_data["recent"]),
            "last_city": user_data.get("last_city"),
            "first_seen": user_data.get("first_seen"),
            "last_active": user_data.get("last_active")
        }


# Глобальный экземпляр менеджера
user_manager = UserDataManager()