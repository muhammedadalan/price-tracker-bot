import re
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

def fetch_price(url: str, css_selector: str) -> float | None:
    """Belirtilen URL'deki CSS seçicisinden fiyatı çeker ve float döndürür."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"[HATA] İstek başarısız ({url}): {exc}")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    element = soup.select_one(css_selector)
    if not element:
        print(f"[UYARI] Seçici bulunamadı: {css_selector}")
        return None

    raw_text = element.get_text(strip=True)
    # Sadece rakam, nokta ve virgülü bırak
    cleaned = re.sub(r"[^\d.,]", "", raw_text)
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")

    try:
        return float(cleaned)
    except ValueError:
        print(f"[HATA] Fiyat dönüştürülemedi: {raw_text}")
        return None