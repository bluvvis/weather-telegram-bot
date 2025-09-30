"""
Менеджер панелей - отслеживание и удаление старых панелей
"""

from typing import Dict, List
from .telegram_api import delete_message


class PanelManager:
    """Управление панелями интерфейса в чате"""
    
    def __init__(self):
        # Структура: {chat_id: [list_of_message_ids]}
        self._active_panels: Dict[int, List[int]] = {}
    
    def add_panel(self, chat_id: int, message_id: int):
        """Добавляет панель в отслеживаемые"""
        if chat_id not in self._active_panels:
            self._active_panels[chat_id] = []
        
        self._active_panels[chat_id].append(message_id)
        print(f"📋 Добавляю панель {message_id} для chat_id {chat_id}. Всего панелей: {len(self._active_panels[chat_id])}")
    
    def clear_all_panels(self, chat_id: int):
        """Удалить все активные панели пользователя"""
        if chat_id in self._active_panels:
            # Удаляем все панели
            for message_id in self._active_panels[chat_id]:
                delete_message(chat_id, message_id)
            
            # Очищаем список
            del self._active_panels[chat_id]
    
    def clear_old_panels(self, chat_id: int):
        """Удаляет все старые панели для пользователя"""
        if chat_id not in self._active_panels:
            return
        
        print(f"🧹 Очищаю старые панели для chat_id {chat_id}, всего панелей: {len(self._active_panels[chat_id])}")
        for message_id in self._active_panels[chat_id].copy():
            print(f"🗑️ Удаляю панель с message_id: {message_id}")
            success = delete_message(chat_id, message_id)
            if success:
                print(f"✅ Панель {message_id} успешно удалена")
                self._active_panels[chat_id].remove(message_id)
            else:
                print(f"❌ Не удалось удалить панель {message_id}")
        
        # Очищаем пустой список если все панели удалены
        if not self._active_panels[chat_id]:
            del self._active_panels[chat_id]
            print(f"🗑️ Удалил пустой список панелей для chat_id {chat_id}")
    
    def get_active_panels(self, chat_id: int) -> List[int]:
        """Получить список активных панелей для пользователя"""
        return self._active_panels.get(chat_id, [])
    
    def remove_panel(self, chat_id: int, message_id: int):
        """Убрать панель из отслеживания"""
        if chat_id in self._active_panels and message_id in self._active_panels[chat_id]:
            self._active_panels[chat_id].remove(message_id)
            
            # Если панелей не осталось, удаляем запись
            if not self._active_panels[chat_id]:
                del self._active_panels[chat_id]


# Создаем глобальный экземпляр менеджера панелей
panel_manager = PanelManager()