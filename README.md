# Price Tracker Bot

Belirlenen ürünlerin fiyatlarını web üzerinden takip eden, fiyat geçmişini SQLite veritabanına kaydeden ve hedef fiyata ulaşıldığında Telegram üzerinden bildirim gönderen Python botu.

## Özellikler

- `products.json` üzerinden çoklu ürün takibi
- `BeautifulSoup` ile HTML üzerinden otomatik fiyat çekme
- `SQLite` veritabanında zaman damgalı fiyat geçmişi kaydı
- Hedef fiyatın altına düşüldüğünde Telegram Bot API ile anlık bildirim

## Kurulum

1. Repoyu klonlayın:
   ```bash
   git clone [https://github.com/muhammedadalan/price-tracker-bot.git](https://github.com/muhammedadalan/price-tracker-bot.git)
   cd price-tracker-bot
   ```

2. Sanal ortam oluşturun ve aktif edin:
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```

3. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

4. (Opsiyonel) Telegram bildirimleri için `.env.example` dosyasını `.env` olarak kopyalayıp kendi bilgilerinizi girin.

## Kullanım

Takip etmek istediğiniz ürünleri `products.json` dosyasına ekleyin ve botu çalıştırın:

```bash
python src/main.py
```

## Kullanılan Teknolojiler

- Python 3
- Requests & BeautifulSoup4
- SQLite3
- python-dotenv