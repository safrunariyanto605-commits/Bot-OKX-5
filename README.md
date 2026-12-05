Bot OKX 5 — Otak BOT 1 (Sniper 25 Coin)
Otak utama = BOT 1. Dashboard ikut BOT 1. Kalau konflik, BOT 1 menang.
ENGINE hanya donor / veto, tidak boleh ganti Entry / SL / TP BOT 1.

Yang dipegang dari patokan awal
Scalping M15, 15 menit sampai 3 jam
Sinyal SELL / BUY dari skor total, bukan dari 1 indikator
Entry, SL, TP1 RR 1:2, TP2 RR 1:3, TP3 RR 1:4
Contoh patokan yang sudah diverifikasi:
BTCUSDT SELL Entry 59608.00, SL 59805.26, TP1 59213.48, TP2 59016.22, TP3 58818.96, Confidence 55%, Skor -2
Sinyal batal kalau breakout jelas di atas EMA50 + RSI tembus 55, atau candle M15 tutup solid di atas swing high terdekat
Sniper — bukan cuma 1 koin
Bot scan 25 koin terus. Mana ada sinyal, disitu dihajar.
Bukan cuma BTC, bukan cuma 1 pair, bukan cuma 1 posisi.
Qty dihitung per koin yang kena sniper, pakai lot koin itu.

Scoring BOT 1
EMA20 di bawah EMA50 = -2 (bearish kuat) / di atas = +2
Harga di bawah EMA100 = -1 / di atas = +1
RSI14 netral = 0
Posisi tengah range = 0
Perubahan 24h naik = +1 / turun = -1
Total -2 = SELL, Confidence 55%
Mapping confidence: total skor -> confidence, -2 = 55
QTY Per Coin
Risk $ = Balance x Risk% / 100
Jarak SL = |Entry - SL|
Qty mentah = Risk $ / Jarak SL
Qty final = Qty mentah dibulatkan KE BAWAH ke lot koin itu
Notional = Qty final x Entry
Margin = Notional / Leverage
Kontrak OKX = Qty final / ctVal
Kalau Notional < 10 USDT, Qty dinaikkan sampai Notional cukup, tampilkan warning risk baru
4 Token OKX
Disimpan di env, jangan hardcode di repo:

OKX_API_KEY
OKX_SECRET_KEY
OKX_PASSPHRASE
DASHBOARD_API_TOKEN
Setup sekali saja, jarang dilihat. Di dashboard, blok ini di paling bawah.

Struktur
bot_okx_5.py — otak utama
config.json — daftar 25 koin + lot + setting
requirements.txt
.env.example
Cara jalan
pip install -r requirements.txt
cp .env.example .env
# isi 4 token di .env
python bot_okx_5.py
Disclaimer
Bukan ajakan membeli / menjual. Trading berisiko. Keputusan ada di tangan kamu.

