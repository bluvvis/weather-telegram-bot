"""
Telegram API клиент
"""

import json
import urllib.request
import urllib.parse
from typing import Optional, Dict

from .config import TELEGRAM_API_URL


def make_request(method: str, params: Optional[Dict] = None, use_get: bool = False) -> Optional[Dict]:
    """Упрощенный HTTP запрос к Telegram API"""
    try:
        url = f"{TELEGRAM_API_URL}/{method}"
        
        if params and use_get:
            # GET запрос с параметрами в URL
            query_string = urllib.parse.urlencode(params)
            url = f"{url}?{query_string}"
            request = urllib.request.Request(url)
        elif params:
            # POST запрос с параметрами в теле
            data = urllib.parse.urlencode(params).encode('utf-8')
            request = urllib.request.Request(url, data=data)
        else:
            request = urllib.request.Request(url)
            
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
            
    except Exception as e:
        print(f"Ошибка HTTP запроса: {e}")
        return None


def send_message(chat_id: int, text: str, reply_markup: Optional[str] = None) -> bool:
    """Отправка сообщения"""
    params = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'Markdown'
    }
    
    if reply_markup:
        params['reply_markup'] = reply_markup
    
    result = make_request('sendMessage', params)
    return result is not None and result.get('ok', False)


def send_photo(chat_id: int, photo_path: str, caption: str = "", reply_markup: Optional[str] = None) -> bool:
    """Отправка фото с подписью"""
    try:
        import urllib.request
        import urllib.parse
        import mimetypes
        import os
        
        url = f"{TELEGRAM_API_URL}/sendPhoto"
        
        # Создаем multipart/form-data
        boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
        
        # Подготавливаем данные
        form_data = []
        
        # Добавляем chat_id
        form_data.append(f'--{boundary}'.encode())
        form_data.append(b'Content-Disposition: form-data; name="chat_id"')
        form_data.append(b'')
        form_data.append(str(chat_id).encode())
        
        # Добавляем caption если есть
        if caption:
            form_data.append(f'--{boundary}'.encode())
            form_data.append(b'Content-Disposition: form-data; name="caption"')
            form_data.append(b'')
            form_data.append(caption.encode())
            
            form_data.append(f'--{boundary}'.encode())
            form_data.append(b'Content-Disposition: form-data; name="parse_mode"')
            form_data.append(b'')
            form_data.append(b'Markdown')
        
        # Добавляем reply_markup если есть
        if reply_markup:
            form_data.append(f'--{boundary}'.encode())
            form_data.append(b'Content-Disposition: form-data; name="reply_markup"')
            form_data.append(b'')
            form_data.append(reply_markup.encode())
        
        # Добавляем файл
        form_data.append(f'--{boundary}'.encode())
        filename = os.path.basename(photo_path)
        form_data.append(f'Content-Disposition: form-data; name="photo"; filename="{filename}"'.encode())
        
        # Определяем MIME тип
        mime_type = mimetypes.guess_type(photo_path)[0] or 'application/octet-stream'
        form_data.append(f'Content-Type: {mime_type}'.encode())
        form_data.append(b'')
        
        # Читаем файл
        with open(photo_path, 'rb') as f:
            file_data = f.read()
        form_data.append(file_data)
        
        form_data.append(f'--{boundary}--'.encode())
        
        # Собираем данные
        body = b'\r\n'.join(form_data)
        
        # Создаем запрос
        request = urllib.request.Request(url, data=body)
        request.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
        
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('ok', False)
            
    except Exception as e:
        print(f"Ошибка отправки фото: {e}")
        return False


def get_updates(offset: int = 0) -> Optional[Dict]:
    """Получение обновлений"""
    params = {
        'offset': offset,
        'timeout': 10,
        'limit': 10
    }
    
    return make_request('getUpdates', params, use_get=True)