"""
Paralimpik Halter Telegram Botu
Otomatik haber, takvim ve yayın bilgisi gönderir.
"""

import os
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import asyncio

# --- YAPILANDIRMA ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "BURAYA_BOT_TOKEN_YAZ")
CHAT_ID   = os.getenv("CHAT_ID",   "BURAYA_CHAT_ID_YAZ")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- 2026 TURNUVA TAKVİMİ ---
TURNUVALAR = [
    {
        "ad": "Avrupa Açık Şampiyonası",
        "yer": "Tiflis, Gürcistan",
        "tarih": "2026-03-01",
        "bitis": "2026-03-06",
        "durum": "Tamamlandı",
        "yayin": [
            "🌐 World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting",
            "🌐 Paralympic.org canlı yayın",
        ],
        "la28_puan": True,
    },
    {
        "ad": "Asya-Okyanusya Açık Şampiyonası",
        "yer": "Bangkok, Tayland",
        "tarih": "2026-04-07",
        "bitis": "2026-04-12",
        "durum": "Tamamlandı",
        "yayin": [
            "🌐 World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting",
            "🌐 Paralympic.org canlı yayın",
        ],
        "la28_puan": True,
    },
    {
        "ad": "Afrika Açık Şampiyonası",
        "yer": "Oran, Cezayir",
        "tarih": "2026-05-21",
        "bitis": "2026-05-24",
        "durum": "Bu hafta!",
        "yayin": [
            "🌐 World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting",
            "🌐 Paralympic.org canlı yayın",
        ],
        "la28_puan": True,
    },
    {
        "ad": "Pan Amerika Şampiyonası",
        "yer": "Belirsiz",
        "tarih": "2026-09-01",
        "bitis": "2026-09-07",
        "durum": "Yaklaşıyor",
        "yayin": [
            "🌐 World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting",
            "🌐 Paralympic.org canlı yayın",
        ],
        "la28_puan": True,
    },
    {
        "ad": "Dünya Para Halter Şampiyonası",
        "yer": "Belirsiz",
        "tarih": "2027-01-01",
        "bitis": "2027-01-09",
        "durum": "2027",
        "yayin": [
            "🌐 World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting",
            "🌐 Paralympic.org canlı yayın",
            "📺 Eurovision Sport (Avrupa üyelerinde ücretsiz)",
        ],
        "la28_puan": True,
    },
    {
        "ad": "Los Angeles 2028 Paralimpik Oyunları",
        "yer": "Los Angeles, ABD",
        "tarih": "2028-08-15",
        "bitis": "2028-08-27",
        "durum": "LA28",
        "yayin": [
            "📺 ABD: NBC / Peacock / USA Network",
            "📺 Türkiye: TRT Spor (bekleniyor)",
            "🌐 Paralympic.org global yayın (ücretsiz)",
            "📺 Avrupa: Eurovision Sport (ücretsiz)",
        ],
        "la28_puan": False,
    },
]

# --- HABER ÇEKİCİ ---
def haber_cek():
    """World Para Powerlifting sitesinden son haberleri çeker."""
    try:
        url = "https://www.paralympic.org/powerlifting/news"
        headers = {"User-Agent": "Mozilla/5.0 (compatible; ParalimpikBot/1.0)"}
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        haberler = []

        # Haber kartlarını bul
        for kart in soup.select("article, .news-item, .card")[:5]:
            baslik_el = kart.select_one("h2, h3, h4, .title, .headline")
            link_el   = kart.select_one("a[href]")
            tarih_el  = kart.select_one("time, .date, .published")

            if not baslik_el:
                continue

            baslik = baslik_el.get_text(strip=True)
            link   = link_el["href"] if link_el else ""
            tarih  = tarih_el.get_text(strip=True) if tarih_el else ""

            if link and not link.startswith("http"):
                link = "https://www.paralympic.org" + link

            if baslik and len(baslik) > 10:
                haberler.append({"baslik": baslik, "link": link, "tarih": tarih})

        return haberler[:5] if haberler else None

    except Exception as e:
        logger.error(f"Haber çekme hatası: {e}")
        return None


# --- MESAJ FORMATLARI ---
def haber_mesaji_olustur(haberler):
    if not haberler:
        return (
            "🏋️ *Paralimpik Halter Haberleri*\n\n"
            "⚠️ Şu an siteye erişilemiyor. "
            "Haberlere şuradan bakabilirsin:\n"
            "👉 [World Para Powerlifting Haberler](https://www.paralympic.org/powerlifting/news)"
        )

    metin = "🏋️ *Paralimpik Halter — Son Haberler*\n"
    metin += f"_Güncelleme: {datetime.now().strftime('%d.%m.%Y %H:%M')}_\n\n"

    for i, h in enumerate(haberler, 1):
        metin += f"*{i}.* {h['baslik']}\n"
        if h.get("tarih"):
            metin += f"   📅 {h['tarih']}\n"
        if h.get("link"):
            metin += f"   🔗 [Habere git]({h['link']})\n"
        metin += "\n"

    metin += "——————————————\n"
    metin += "🌐 [Tüm haberler için tıkla](https://www.paralympic.org/powerlifting/news)"
    return metin


def takvim_mesaji_olustur():
    bugun = datetime.now().date()
    metin = "📅 *2026-2028 Paralimpik Halter Takvimi*\n\n"

    for t in TURNUVALAR:
        bas  = datetime.strptime(t["tarih"], "%Y-%m-%d").date()
        bitis = datetime.strptime(t["bitis"], "%Y-%m-%d").date()

        # Emoji belirle
        if t["durum"] == "Tamamlandı":
            emoji = "✅"
        elif bugun >= bas and bugun <= bitis:
            emoji = "🔴 CANLI"
        elif t["durum"] == "Bu hafta!":
            emoji = "🔥"
        elif t["durum"] == "LA28":
            emoji = "🥇"
        else:
            emoji = "⏳"

        metin += f"{emoji} *{t['ad']}*\n"
        metin += f"   📍 {t['yer']}\n"
        metin += f"   🗓 {bas.strftime('%d.%m.%Y')} – {bitis.strftime('%d.%m.%Y')}\n"
        if t["la28_puan"]:
            metin += "   🎯 LA28 eleme puanı\n"
        metin += "\n"

    metin += "——————————————\n"
    metin += "🌐 [Resmi takvim](https://www.paralympic.org/powerlifting/events)"
    return metin


def yayin_mesaji_olustur(turnuva_adi=None):
    """Belirtilen turnuva için ya da yaklaşan turnuvaların yayın bilgisini verir."""
    bugun = datetime.now().date()
    metin = "📺 *Yayın Kanalları & Canlı İzleme*\n\n"

    for t in TURNUVALAR:
        bas  = datetime.strptime(t["tarih"], "%Y-%m-%d").date()
        bitis = datetime.strptime(t["bitis"], "%Y-%m-%d").date()
        
        # Sadece yaklaşan veya devam eden turnuvaları göster
        if bitis < bugun and t["durum"] == "Tamamlandı":
            continue
        if turnuva_adi and turnuva_adi.lower() not in t["ad"].lower():
            continue

        metin += f"🏆 *{t['ad']}*\n"
        metin += f"📍 {t['yer']} | 🗓 {bas.strftime('%d.%m.%Y')}\n\n"
        
        for kanal in t["yayin"]:
            metin += f"   {kanal}\n"
        metin += "\n"

    metin += "——————————————\n"
    metin += "💡 *İpucu:* World Para Powerlifting'in resmi YouTube kanalı\n"
    metin += "tüm büyük turnuvaları ücretsiz yayınlar.\n"
    metin += "👉 [YouTube kanalına git](https://www.youtube.com/@ParaPowerlifting)\n\n"
    metin += "⚠️ Türkiye yayıncısı için TRT Spor veya bağlı kuruluşları takip et."
    return metin


def sonuclar_mesaji_olustur():
    """Cairo 2025 Dünya Şampiyonası güncel Türk sonuçları."""
    return (
        "🏅 *Cairo 2025 Dünya Şampiyonası — Türkiye Sonuçları*\n\n"
        "🥇 *Abdullah Kayapınar* — Erkekler 49 kg\n"
        "   Kaldırış: 179 kg | 🏆 ALTIN MADALYA\n\n"
        "🥈 *Besra Duman* — Kadınlar 55 kg\n"
        "   Kaldırış: 121 kg | 🥈 GÜMÜŞ MADALYA\n\n"
        "——————————————\n"
        "📊 *Genel Tablo (ilk 5)*\n"
        "1️⃣ Çin — 8 Altın\n"
        "2️⃣ Nijerya — 3 Altın\n"
        "3️⃣ İran — 2 Altın\n"
        "4️⃣ Mısır — 2 Altın\n"
        "5️⃣ Türkiye — 1 Altın, 1 Gümüş ✅\n\n"
        "🌐 [Tam sonuçlar](https://www.paralympic.org/powerlifting/news)"
    )


# --- BOT KOMUTLARI ---
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏋️ *Paralimpik Halter Botu'na hoş geldin!*\n\n"
        "Komutlar:\n"
        "📰 /haberler — Son haberler\n"
        "📅 /takvim — 2026-2028 turnuva takvimi\n"
        "📺 /yayin — Nerede izlerim?\n"
        "🏅 /sonuclar — Türkiye sonuçları\n\n"
        "Bot sabah 08:00 ve akşam 18:00'de otomatik haber gönderir.",
        parse_mode="Markdown"
    )


async def cmd_haberler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Haberler çekiliyor...", parse_mode="Markdown")
    haberler = haber_cek()
    await update.message.reply_text(
        haber_mesaji_olustur(haberler),
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


async def cmd_takvim(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        takvim_mesaji_olustur(),
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


async def cmd_yayin(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        yayin_mesaji_olustur(),
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


async def cmd_sonuclar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        sonuclar_mesaji_olustur(),
        parse_mode="Markdown",
        disable_web_page_preview=True
    )


# --- OTOMATİK GÖREV ---
def otomatik_haber_gonder():
    """APScheduler tarafından periyodik çağrılır."""
    async def _gonder():
        bot = Bot(token=BOT_TOKEN)
        haberler = haber_cek()
        mesaj = haber_mesaji_olustur(haberler)
        await bot.send_message(
            chat_id=CHAT_ID,
            text=mesaj,
            parse_mode="Markdown",
            disable_web_page_preview=True
        )
    asyncio.run(_gonder())


# --- ANA FONKSİYON ---
def main():
    # Scheduler başlat (sabah 08:00 ve akşam 18:00)
    scheduler = BackgroundScheduler(timezone="Europe/Istanbul")
    scheduler.add_job(otomatik_haber_gonder, "cron", hour=8,  minute=0)
    scheduler.add_job(otomatik_haber_gonder, "cron", hour=18, minute=0)
    scheduler.start()
    logger.info("Zamanlayıcı başlatıldı: 08:00 ve 18:00 haberleri aktif")

    # Bot başlat
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",    start))
    app.add_handler(CommandHandler("haberler", cmd_haberler))
    app.add_handler(CommandHandler("takvim",   cmd_takvim))
    app.add_handler(CommandHandler("yayin",    cmd_yayin))
    app.add_handler(CommandHandler("sonuclar", cmd_sonuclar))

    logger.info("Bot çalışıyor...")
    app.run_polling()


if __name__ == "__main__":
    main()
