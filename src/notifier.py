import os
import requests

def send_telegram_alert(product_name: str, price: float, target_price: float, url: str) -> None:
    """Hedef fiyata ulaşıldığında Telegram mesajı gönderir."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("[BİLGİ] Telegram bilgileri (.env) tanımlı değil, konsola yazdırılıyor:")
        print(f"FİYAT DÜŞTÜ: {product_name} -> {price} (Hedef: {target_price}) | {url}")
        return

    message = (
        f"🚨 *Fiyat Düştü!*\n\n"
        f"📦 *Ürün:* {product_name}\n"
        f"💰 *Güncel Fiyat:* {price}\n"
        f"🎯 *Hedef Fiyat:* {target_price}\n"
        f"🔗 [Ürüne Git]({url})"
    )

    api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}

    try:
        resp = requests.post(api_url, json=payload, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as exc:
        print(f"[HATA] Telegram bildirimi gönderilemedi: {exc}")