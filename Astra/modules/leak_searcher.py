import requests
import json
from utils.progress_bar import show_progress
from pystyle import Colors, Colorate

LEAKOSINT_API_URL = "https://leakosintapi.com/"

def print_leak_tree(data, prefix="", is_last=True):
    if isinstance(data, dict):
        items = list(data.items())
        for i, (key, value) in enumerate(items):
            is_last_item = i == len(items) - 1
            current_prefix = "└─ " if is_last_item else "├─ "
            line = f"{prefix}{current_prefix}{key}:"
            print(Colorate.Horizontal(Colors.blue_to_purple, line))
            
            if isinstance(value, (dict, list)):
                next_prefix = prefix + ("   " if is_last_item else "│  ")
                print_leak_tree(value, next_prefix, is_last_item)
            else:
                next_prefix = prefix + ("   " if is_last_item else "│  ")
                line = f"{next_prefix}└─ {value}"
                print(Colorate.Horizontal(Colors.purple_to_blue, line))
    elif isinstance(data, list):
        for i, item in enumerate(data):
            is_last_item = i == len(data) - 1
            current_prefix = "└─ " if is_last_item else "├─ "
            line = f"{prefix}{current_prefix}[{i}]"
            print(Colorate.Horizontal(Colors.blue_to_purple, line))
            if isinstance(item, (dict, list)):
                next_prefix = prefix + ("   " if is_last_item else "│  ")
                print_leak_tree(item, next_prefix, is_last_item)
            else:
                next_prefix = prefix + ("   " if is_last_item else "│  ")
                line = f"{next_prefix}└─ {item}"
                print(Colorate.Horizontal(Colors.purple_to_blue, line))

def search_leak(api_key, query, limit=100, lang="ru"):
    if not api_key:
        return {"error": "API-ключ не указан"}
    
    if not query:
        return {"error": "Поисковый запрос не указан"}
    if limit < 10:
        limit = 10
    elif limit > 10000:
        limit = 10000
    data = {
        "token": api_key,
        "request": query,
        "limit": limit,
        "lang": lang
    }
    
    try:
        show_progress("Выполняется поиск в LeakOSINT", 2)
        response = requests.post(LEAKOSINT_API_URL, json=data, timeout=30)
        response.raise_for_status()
        
        result_data = response.json()
        if isinstance(result_data, dict):
            if "error" in result_data:
                return {"error": result_data.get("error", "Неизвестная ошибка")}
            if "status" in result_data and result_data.get("status") == "success":
                formatted = format_leak_results(result_data)
                print_leak_tree(formatted)
                return formatted
            elif "data" in result_data:
                formatted = format_leak_results(result_data)
                print_leak_tree(formatted)
                return formatted
            else:
                formatted = format_leak_results(result_data)
                print_leak_tree(formatted)
                return formatted
        elif isinstance(result_data, list):
            result = {
                "найдено_записей": len(result_data),
                "результаты": result_data
            }
            print_leak_tree(result)
            return result
        else:
            result = {"результаты": result_data}
            print_leak_tree(result)
            return result
            
    except requests.exceptions.Timeout:
        return {"error": "Превышено время ожидания ответа от API"}
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return {"error": "Неверный API-ключ или токен истёк"}
        elif e.response.status_code == 501:
            return {"error": "Ошибка API: данные должны быть отправлены в формате JSON"}
        elif e.response.status_code == 429:
            return {"error": "Превышен лимит запросов. Попробуйте позже"}
        else:
            return {"error": f"HTTP ошибка {e.response.status_code}: {str(e)}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Ошибка при выполнении запроса: {str(e)}"}
    except json.JSONDecodeError:
        return {"error": "Не удалось распарсить ответ от сервера"}
    except Exception as e:
        return {"error": f"Неожиданная ошибка: {str(e)}"}


def format_leak_results(data):
    formatted = {
        "запрос": data.get("request", "Не указан"),
        "статус": data.get("status", "unknown")
    }
    if "data" in data:
        leak_data = data["data"]
        
        if isinstance(leak_data, list):
            formatted["найдено_записей"] = len(leak_data)
            formatted["результаты"] = leak_data
        elif isinstance(leak_data, dict):
            if "results" in leak_data:
                results = leak_data["results"]
                formatted["найдено_записей"] = len(results) if isinstance(results, list) else 1
                formatted["результаты"] = results
            elif "leaks" in leak_data:
                leaks = leak_data["leaks"]
                formatted["найдено_записей"] = len(leaks) if isinstance(leaks, list) else 1
                formatted["результаты"] = leaks
            else:
                formatted["найдено_записей"] = 1
                formatted["результаты"] = [leak_data]
        else:
            formatted["результаты"] = leak_data
    else:
        if "results" in data:
            results = data["results"]
            formatted["найдено_записей"] = len(results) if isinstance(results, list) else 1
            formatted["результаты"] = results
        elif "leaks" in data:
            leaks = data["leaks"]
            formatted["найдено_записей"] = len(leaks) if isinstance(leaks, list) else 1
            formatted["результаты"] = leaks
        else:
            formatted["полные_данные"] = data
    if "meta" in data:
        formatted["метаинформация"] = data["meta"]
    
    if "limit" in data:
        formatted["лимит_поиска"] = data["limit"]
    
    if "cost" in data:
        formatted["стоимость_запроса"] = data["cost"]
    
    return formatted

