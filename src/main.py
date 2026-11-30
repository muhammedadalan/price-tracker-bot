import json
from pathlib import Path
from dotenv import load_dotenv

from database import init_db, save_price
from notifier import send_telegram_alert
from scraper import fetch_price

def run() -> None:
    load_dotenv()
    init_db()

    products_file = Path("products.json")
    products = json.loads(products_file.read_text(encoding="utf-8"))

    for item in products:
        name = item["name"]
        url = item["url"]
        selector = item["css_selector"]
        target = float(item["target_price"])

        price = fetch_price(url, selector)
        if price is None:
            continue

        save_price(name, url, price)
        print(f"[OK] {name}: {price} (Hedef: {target})")

        if price <= target:
            send_telegram_alert(name, price, target, url)

if __name__ == "__main__":
    run()