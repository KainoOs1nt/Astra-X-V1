import requests
from utils.progress_bar import show_progress_steps

def get_ip_info_ipapi(ip):
    """Получение информации об IP через ipapi.co (публичный API)"""
    try:
        url = f"https://ipapi.co/{ip}/json/"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, timeout=10, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if "error" not in data:
                return {
                    "ip": data.get("ip"),
                    "city": data.get("city"),
                    "region": data.get("region"),
                    "country_name": data.get("country_name"),
                    "country_code": data.get("country_code"),
                    "postal": data.get("postal"),
                    "latitude": data.get("latitude"),
                    "longitude": data.get("longitude"),
                    "timezone": data.get("timezone"),
                    "org": data.get("org"),
                    "asn": data.get("asn")
                }
    except:
        pass
    return None

def get_ip_info_ipapi_com(ip):
    """Получение информации об IP через ip-api.com (публичный API)"""
    try:
        url = f"http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,query"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, timeout=10, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                return {
                    "ip": data.get("query"),
                    "city": data.get("city"),
                    "region": data.get("regionName"),
                    "country_name": data.get("country"),
                    "country_code": data.get("countryCode"),
                    "postal": data.get("zip"),
                    "latitude": data.get("lat"),
                    "longitude": data.get("lon"),
                    "timezone": data.get("timezone"),
                    "org": data.get("org") or data.get("isp"),
                    "asn": data.get("as")
                }
    except:
        pass
    return None

def get_ip_info_geojs(ip):
    """Резервный метод через geojs.io"""
    try:
        url = f"https://get.geojs.io/v1/ip/geo/{ip}.json"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, timeout=10, headers=headers)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                data = data[0]
            return {
                "ip": data.get("ip"),
                "city": data.get("city"),
                "region": data.get("region"),
                "country_name": data.get("country"),
                "country_code": data.get("country_code"),
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "timezone": data.get("timezone"),
                "org": data.get("organization")
            }
    except:
        pass
    return None

def analyze_ip(ip):
    result = {"введённый_ip": ip}
    
    steps = ["Получение информации об IP"]
    show_progress_steps(steps, 0.3)
    
    # Пробуем получить информацию через разные публичные API
    ip_info = get_ip_info_ipapi(ip)
    if not ip_info:
        ip_info = get_ip_info_ipapi_com(ip)
    if not ip_info:
        ip_info = get_ip_info_geojs(ip)
    
    if ip_info:
        result["информация_об_ip"] = {
            "ip": ip_info.get("ip", ip),
            "город": ip_info.get("city"),
            "регион": ip_info.get("region"),
            "страна": ip_info.get("country_name"),
            "код_страны": ip_info.get("country_code"),
            "почтовый_индекс": ip_info.get("postal"),
            "широта": ip_info.get("latitude"),
            "долгота": ip_info.get("longitude"),
            "временная_зона": ip_info.get("timezone"),
            "провайдер": ip_info.get("org"),
            "asn": ip_info.get("asn")
        }
    else:
        result["информация_об_ip"] = {"ошибка": "Не удалось получить информацию об IP-адресе"}
    
    return result
