# Paralimpik Halter Telegram Botu

Dünya Para Powerlifting haberlerini, turnuva takvimini ve yayın bilgilerini
otomatik olarak Telegram üzerinden gönderen bot.

## Kurulum (5 adım)

### 1. Bot token al
Telegram'da @BotFather'a yaz → /newbot → token kopyala

### 2. Chat ID öğren
Bota bir mesaj gönder, sonra tarayıcıda şunu aç:
```
https://api.telegram.org/bot<TOKEN>/getUpdates
```
JSON içindeki "id" değeri senin chat ID'n.

### 3. Kütüphaneleri yükle
```bash
pip install -r requirements.txt
```

### 4. .env dosyasını oluştur
.env.example dosyasını .env olarak kopyala ve değerleri doldur:
```
BOT_TOKEN=1234567890:ABCdef...
CHAT_ID=123456789
```

### 5. Çalıştır
```bash
python bot.py
```

## Komutlar
- /start — Karşılama mesajı
- /haberler — Son haberler (paralympic.org'dan çekilir)
- /takvim — 2026-2028 turnuva takvimi
- /yayin — Nerede izlenir (kanal/yayın bilgisi)
- /sonuclar — Türkiye sonuçları (Cairo 2025)

## Otomatik Gönderim
Bot her gün 08:00 ve 18:00'de (İstanbul saati) otomatik haber gönderir.

## Railway ile 7/24 Hosting (Ücretsiz)
1. GitHub'a yükle
2. railway.app'te GitHub ile giriş yap
3. New Project → Repo seç
4. Variables → BOT_TOKEN ve CHAT_ID ekle
5. Deploy

## Yayın Kanalları
- World Para Powerlifting YouTube: youtube.com/@ParaPowerlifting
- Paralympic.org canlı yayın (ücretsiz)
- LA28 için: NBC, Peacock (ABD) | TRT Spor (Türkiye, bekleniyor)
