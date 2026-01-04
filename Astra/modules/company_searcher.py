import requests
import json
from utils.progress_bar import show_progress

API_KEY = "dqVIu8bhBgqvCUWI"

def search_company(company_name):
    if not company_name:
        return {"error": "Название компании не может быть пустым"}

    url = f"https://api.ofdata.ru/v2/search?key={API_KEY}&by=name&obj=org&query={company_name}"
    try:
        show_progress("Выполняется поиск компании", 1.5)
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get('meta', {}).get('status') == 'ok':
            records = data.get('data', {}).get('Записи', data.get('data', {}))
            if isinstance(records, list):
                cleaned_records = records
            elif isinstance(records, dict):
                cleaned_records = [records] if records else []
            else:
                cleaned_records = []

            result = []
            for item in cleaned_records:
                filtered_item = {
                    k: v for k, v in item.items()
                    if v is not None and k not in ['Учред', 'Руковод']
                }
                result.append(filtered_item)

            if not result:
                return {"message": "Данные не найдены"}
            return result
        else:
            return {"error": "Ошибка при получении данных от API"}
    except Exception as e:
        return {"error": f"Ошибка при выполнении запроса: {e}"}