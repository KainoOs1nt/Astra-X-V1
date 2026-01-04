import requests
import time
import random
from bs4 import BeautifulSoup
from utils.progress_bar import show_progress_steps

NUMVERIFY_API_KEY = "efc30c7bf67b1edd94f34339498d1f66"
OPENCAGE_API_KEY = "160a61d3b93545b2a9c21c5fc06307c1"

def validate_and_get_info(num, access_key):
    url = f"http://apilayer.net/api/validate?access_key={access_key}&number={num}&country_code=RU&format=1"
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.json()
    except:
        return {"valid": False}


def get_coordinates(city, api_key):
    if not city:
        return None, None
    try:
        r = requests.get(f"https://api.opencagedata.com/geocode/v1/json?q={requests.utils.quote(city)}&key={api_key}&limit=1&language=ru", timeout=10)
        data = r.json()
        if data.get('results'):
            g = data['results'][0]['geometry']
            return g['lat'], g['lng']
    except:
        pass
    return None, None

def get_whatsapp_link(num):
    clean = "".join(filter(str.isdigit, num))
    if not clean:
        return None
    try:
        r = requests.head(f"https://wa.me/{clean}", allow_redirects=True, timeout=8)
        if r.status_code in (200, 405):
            return f"https://wa.me/{clean}"
    except:
        pass
    return None

def get_telegram_link(num):
    clean = "".join(filter(str.isdigit, num))
    return f"https://t.me/+{clean}" if clean else None

def scrape_odnoklassniki(num):
    time.sleep(random.uniform(1.5, 3.5))
    agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/129.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/129.0.0.0 Safari/537.36",
    ]
    headers = {"User-Agent": random.choice(agents)}
    session = requests.Session()
    session.headers.update(headers)
    try:
        session.get(f'https://www.ok.ru/dk?st.cmd=anonymMain&st.accRecovery=on&st.error=errors.password.wrong&st.email={num}', timeout=10)
        page = session.get('https://www.ok.ru/dk?st.cmd=anonymRecoveryAfterFailedLogin&st._aid=LeftColumn_Login_ForgotPassword', timeout=10)
        soup = BeautifulSoup(page.text, 'html.parser')
        if soup.find('div', {'data-l': 'registrationContainer,offer_contact_rest'}):
            name = soup.find('div', {'class': 'ext-registration_username_header'})
            name = name.get_text(strip=True) if name else "Неизвестно"
            blocks = soup.find_all('div', {'class': 'lstp-t'})
            info = blocks[0].get_text(strip=True) if blocks else ""
            reg = blocks[1].get_text(strip=True) if len(blocks) > 1 else ""
            masked = soup.find('button', {'data-l': 't,phone'})
            masked = masked.get_text(strip=True) if masked else num
            return {
                "found": True,
                "account_name": name,
                "masked_phone": masked,
                "profile_info": info,
                "registration_date": reg,
                "source": "odnoklassniki.ru"
            }
        return {"found": False, "message": "Не привязан", "source": "odnoklassniki.ru"}
    except:
        return {"found": False, "message": "Ошибка запроса", "source": "odnoklassniki.ru"}

def analyze_phone(number):
    result = {"введённый_номер": number}
    
    steps = ["Проверка номера", "Поиск в социальных сетях"]
    show_progress_steps(steps, 0.3)
    
    nv = validate_and_get_info(number, NUMVERIFY_API_KEY)
    result["проверка_номера"] = {
        "действителен": nv.get("valid", False),
        "оператор": nv.get("carrier"),
        "тип_линии": nv.get("line_type"),
        "местоположение": nv.get("location"),
        "страна": nv.get("country_name")
    }
    result["общая_проверка"] = result["проверка_номера"]["действителен"]
    region = result["проверка_номера"].get("местоположение")
    lat, lon = get_coordinates(region, OPENCAGE_API_KEY)
    result["координаты"] = {"широта": lat, "долгота": lon} if lat and lon else None
    result["мессенджеры"] = {
        "whatsapp": get_whatsapp_link(number),
        "telegram": get_telegram_link(number)
    }
    result["одноклассники"] = scrape_odnoklassniki(number)

    return result