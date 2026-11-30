import html
import os
import sqlite3
import time
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

CAMPAIGNS_URL = (
    "https://api.gratis.retter.io/1oakekr4e/CALL/CMS/getCommonCampaigns/CMS"
    "?__culture=tr_TR&__platform=WEB"
)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Origin": "https://www.gratis.com",
    "Referer": "https://www.gratis.com/",
}
DB_PATH = "prices.db"
TR_TZ = timezone(timedelta(hours=3))


def init_campaign_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS seen_campaigns (
            campaign_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            seen_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def is_campaign_seen(conn: sqlite3.Connection, campaign_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM seen_campaigns WHERE campaign_id = ?",
        (campaign_id,),
    ).fetchone()
    return row is not None


def mark_campaign_seen(conn: sqlite3.Connection, campaign_id: str, title: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO seen_campaigns (campaign_id, title, seen_at) VALUES (?, ?, ?)",
        (campaign_id, title, datetime.now(TR_TZ).isoformat()),
    )
    conn.commit()


def fetch_active_campaigns() -> list[dict]:
    response = requests.get(CAMPAIGNS_URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    now_utc = datetime.now(timezone.utc)
    active_list = []

    for item in response.json().get("campaigns", []):
        if not item.get("active"):
            continue

        start_str = item.get("startDate")
        end_str = item.get("endDate")
        if not start_str or not end_str:
            continue

        start_dt = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
        end_dt = datetime.fromisoformat(end_str.replace("Z", "+00:00"))

        if start_dt <= now_utc <= end_dt:
            item["end_tr"] = end_dt.astimezone(TR_TZ).strftime("%d.%m.%Y %H:%M")
            active_list.append(item)

    return active_list


def send_telegram_alert(token: str, chat_id: str, campaign: dict) -> bool:
    title = html.escape(campaign.get("title") or "Yeni Kampanya")
    tag = html.escape(campaign.get("filter") or "Kampanya")
    short_desc = html.escape((campaign.get("shortDescription") or "").strip())
    end_tr = html.escape(campaign["end_tr"])
    url = html.escape(campaign.get("url") or "https://www.gratis.com/kampanyalar")

    message = (
        f"🟣 <b>Yeni Gratis Kampanyası</b>\n"
        f"🏷 <b>[{tag}]</b> {title}\n\n"
        f"{short_desc}\n\n"
        f"⏳ <b>Bitiş:</b> {end_tr}\n"
        f"🔗 {url}"
    )

    api_url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    resp = requests.post(api_url, json=payload, timeout=15)
    return resp.ok


def run_campaign_tracker() -> None:
    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        raise RuntimeError(".env dosyasında TELEGRAM_BOT_TOKEN veya TELEGRAM_CHAT_ID eksik.")

    campaigns = fetch_active_campaigns()
    print(f"Aktif kampanya sayısı: {len(campaigns)}")

    with sqlite3.connect(DB_PATH) as conn:
        init_campaign_table(conn)
        sent_count = 0

        for campaign in campaigns:
            cid = campaign.get("id")
            if not cid or is_campaign_seen(conn, cid):
                continue

            if send_telegram_alert(token, chat_id, campaign):
                mark_campaign_seen(conn, cid, campaign.get("title", ""))
                sent_count += 1
                time.sleep(0.5)

    print(f"Telegram'a gönderilen yeni kampanya sayısı: {sent_count}")


if __name__ == "__main__":
    run_campaign_tracker()