import requests
from utils.progress_bar import show_progress

API_KEY = "dqVIu8bhBgqvCUWI"


def search_inn(inn_value):
    if not inn_value:
        return {"error": "ИНН не может быть пустым"}
    if not inn_value.isdigit():
        return {"error": "ИНН должен содержать только цифры"}
    
    # Используем endpoint /v2/person для поиска по ИНН физического лица
    url = f"https://api.ofdata.ru/v2/person?key={API_KEY}&inn={inn_value}"
    
    try:
        show_progress("Выполняется поиск по ИНН", 1.5)
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get('meta', {}).get('status') == 'ok':
            # Получаем данные
            records = data.get('data', {}).get('Записи', data.get('data', {}))
            
            # Обрабатываем данные
            if isinstance(records, list):
                cleaned_records = records
            elif isinstance(records, dict):
                cleaned_records = [records] if records else []
            else:
                cleaned_records = []
            
            # Фильтруем данные, исключая ненужные поля
            result = []
            for item in cleaned_records:
                filtered_item = {
                    k: v for k, v in item.items()
                    if v is not None and k not in ['Учред', 'Руковод']
                }
                if filtered_item:
                    result.append(filtered_item)
            
            if not result:
                return {"message": "Данные не найдены"}
            return result
        else:
            error_msg = data.get('meta', {}).get('msg') or data.get('meta', {}).get('error') or "Ошибка при получении данных от API"
            return {"error": error_msg}
            
    except requests.exceptions.Timeout:
        return {"error": "Превышено время ожидания ответа от API"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Ошибка соединения: {str(e)}"}
    except Exception as e:
        return {"error": f"Ошибка при выполнении запроса: {e}"}


def clean_results(data):
    """Очистка и форматирование результатов поиска по ИНН"""
    if not data:
        return {"message": "Данные не найдены"}
    
    if isinstance(data, dict) and "error" in data:
        return data
    
    if isinstance(data, dict) and "message" in data:
        return data
    
    if isinstance(data, list):
        return data
    
    return data
