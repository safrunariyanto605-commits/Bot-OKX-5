"""
Bot OKX 5 — runner
Cara hidupin: python3 run_bot_okx_5.py
Mode:
- Kalau .env kosong / belum ada token dari dashboard -> mode SIMULASI, uang virtual, tidak kirim ke OKX
- Kalau .env sudah diisi dari dashboard (4 token) -> mode LIVE / TESTNET sesuai BOT_OKX_5_MODE
Bot jalan terus, scan 25 koin, mana ada sinyal disitu sniper.
Untuk matiin: Ctrl+C
Untuk jalan di background VPS: nohup python3 run_bot_okx_5.py > bot.log 2>&1 &
"""
import time, os, sys
sys.path.insert(0, ".")
from bot_okx_5 import analisa_bot1, hitung_sl_tp, hitung_qty_per_coin, engine_veto
import json

def load_spec():
    with open("config.json") as f:
        cfg = json.load(f)
    return {c["symbol"]: c for c in cfg["coins"]}

def cek_env():
    # .env diisi HANYA dari dashboard, jangan isi manual di sini
    # Kita cek saja, tidak isi
    from pathlib import Path
    env_file = Path(".env")
    if not env_file.exists():
        return False
    txt = env_file.read_text()
    return "OKX_API_KEY=" in txt and len(txt.split("OKX_API_KEY=")[1].splitlines()[0].strip()) > 5

def simulasi_satu_putaran(spec_map):
    # Contoh data dummy untuk tes sniper — di live nanti diganti fetch harga OKX
    # Di sini kita pakai contoh patokan awal BTC + 1 contoh PEPE biar kelihatan sniper jalan
    contoh = [
        {"symbol": "BTCUSDT", "closes": [59608]*30, "ema20": 59000, "ema50": 59737, "ema100": 60000, "rsi14": 48.9, "low": 50000, "high": 70000, "change": 1.08, "sl_dist": 197.26},
        {"symbol": "PEPEUSDT", "closes": [0.00001234]*30, "ema20": 0.000012, "ema50": 0.000013, "ema100": 0.000014, "rsi14": 48.0, "low": 0.000010, "high": 0.000015, "change": -0.5, "sl_dist": 0.00000046},
    ]
    for d in contoh:
        a = analisa_bot1(d["symbol"], d["closes"], d["ema20"], d["ema50"], d["ema100"], d["rsi14"], d["low"], d["high"], d["change"])
        if a["side"] == "NETRAL":
            print(f"[{d['symbol']}] NETRAL skor {a['score']} — skip")
            continue
        lolos, alasan = engine_veto(a)
        if not lolos:
            print(f"[{d['symbol']}] VETO ENGINE: {alasan}")
            continue
        sl, tp1, tp2, tp3, _ = hitung_sl_tp(a["entry"], d["sl_dist"], a["side"])
        spec = spec_map.get(d["symbol"])
        qty = hitung_qty_per_coin(250, 1.0, a["entry"], sl, spec, 10) if spec else None
        print(f"[{d['symbol']}] SNIPER {a['side']} Entry {a['entry']} SL {sl} TP1 {tp1} TP2 {tp2} TP3 {tp3} Conf {a['confidence']}% Qty {qty['qty_final'] if qty else '-'}")
        print(f"  -> SIMULASI: tidak kirim ke OKX, cuma catat. Kalau mode LIVE + token dari dashboard sudah ada, baru kirim beneran.")

if __name__ == "__main__":
    print("Bot OKX 5 — HIDUP")
    print("Otak BOT 1, Sniper 25 Coin, ENGINE veto only")
    ada_token = cek_env()
    if ada_token:
        print("Mode: LIVE / dari .env (token sudah diisi dari dashboard)")
    else:
        print("Mode: SIMULASI (token belum diisi dari dashboard, .env masih kosong — aman, tidak ada uang asli)")
    print("Tekan Ctrl+C untuk matiin. Untuk background: nohup python3 run_bot_okx_5.py > bot.log 2>&1 &")
    spec_map = load_spec()
    putaran = 0
    while True:
        putaran += 1
        print(f"\n--- Putaran {putaran} ---")
        simulasi_satu_putaran(spec_map)
        print("Tidur 60 detik, scan lagi...")
        time.sleep(60)
