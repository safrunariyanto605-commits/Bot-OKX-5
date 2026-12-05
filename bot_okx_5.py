"""
Bot OKX 5 — Otak BOT 1
Sniper 25 Coin, OKX Futures, M15
BOT 1 = MAIN. ENGINE = veto saja, tidak boleh ganti Entry/SL/TP BOT 1.
Patokan awal yang sudah diverifikasi:
  BTCUSDT SELL Entry 59608.00 SL 59805.26 TP1 59213.48 TP2 59016.22 TP3 58818.96 Confidence 55% Skor -2
"""
import os, json, math
from dataclasses import dataclass

# 4 Token OKX — baca dari env, JANGAN hardcode
OKX_API_KEY = os.getenv("OKX_API_KEY", "")
OKX_SECRET_KEY = os.getenv("OKX_SECRET_KEY", "")
OKX_PASSPHRASE = os.getenv("OKX_PASSPHRASE", "")
DASHBOARD_API_TOKEN = os.getenv("DASHBOARD_API_TOKEN", "")

def load_config():
    with open("config.json") as f:
        return json.load(f)

def ema(prices, period):
    if len(prices) < period:
        return None
    k = 2 / (period + 1)
    e = prices[0]
    for p in prices[1:]:
        e = p * k + e * (1 - k)
    return e

def rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(prices)):
        d = prices[i] - prices[i-1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    # pakai 14 terakhir
    g = sum(gains[-period:]) / period
    l = sum(losses[-period:]) / period
    if l == 0:
        return 100.0
    rs = g / l
    return 100 - (100 / (1 + rs))

@dataclass
class Signal:
    symbol: str
    side: str  # BUY / SELL / NETRAL
    entry: float
    sl: float
    tp1: float
    tp2: float
    tp3: float
    score: int
    confidence: int
    reason: str
    invalidasi: str

def score_to_confidence(score: int) -> int:
    # Mapping patokan awal: -2 = 55. Sisanya konsisten dengan BOT 1.
    m = {-4: 72, -3: 64, -2: 55, -1: 52, 0: 50, 1: 52, 2: 55, 3: 64, 4: 72}
    return m.get(score, 50)

def analisa_bot1(symbol, closes, ema20, ema50, ema100, rsi14, low_range, high_range, change_24h):
    """
    BOT 1 murni. Return Signal.
    closes: list harga penutupan. entry = harga terakhir.
    """
    entry = closes[-1]
    score = 0
    notes = []
    # 1. EMA20 vs EMA50
    if ema20 < ema50:
        score += -2; notes.append("EMA20 di bawah EMA50 (-2)")
    elif ema20 > ema50:
        score += 2; notes.append("EMA20 di atas EMA50 (+2)")
    # 2. Harga vs EMA100
    if entry < ema100:
        score += -1; notes.append("Harga di bawah EMA100 (-1)")
    else:
        score += 1; notes.append("Harga di atas EMA100 (+1)")
    # 3. RSI netral = 0, overbought/oversold tegas baru nambah
    if rsi14 >= 70:
        score += -1; notes.append("RSI overbought (-1)")
    elif rsi14 <= 30:
        score += 1; notes.append("RSI oversold (+1)")
    else:
        notes.append(f"RSI {rsi14:.1f} netral (0)")
    # 4. Posisi di range
    pos_pct = 0
    if high_range != low_range:
        pos_pct = (entry - low_range) / (high_range - low_range) * 100
    if pos_pct < 20:
        score += 1; notes.append(f"Posisi {pos_pct:.0f}% range bawah (+1)")
    elif pos_pct > 80:
        score += -1; notes.append(f"Posisi {pos_pct:.0f}% range atas (-1)")
    else:
        notes.append(f"Posisi {pos_pct:.0f}% range tengah (0)")
    # 5. 24h
    if change_24h > 0:
        score += 1; notes.append(f"24h +{change_24h:.2f}% (+1)")
    elif change_24h < 0:
        score += -1; notes.append(f"24h {change_24h:.2f}% (-1)")

    confidence = score_to_confidence(score)
    # Tentukan SL dari jarak ATR / swing — di contoh patokan, jarak SL = 197.26 untuk BTC.
    # Di live, SL dihitung dari swing / ATR. Di sini pakai parameter sl_distance yang dikirim caller.
    # Untuk demo patokan, kita kembalikan score + confidence saja, SL/TP dihitung di hitung_sl_tp().
    side = "SELL" if score <= -2 else ("BUY" if score >= 2 else "NETRAL")
    return {
        "symbol": symbol, "side": side, "score": score,
        "confidence": confidence, "entry": entry,
        "notes": notes, "pos_pct": pos_pct, "rsi": rsi14
    }

def hitung_sl_tp(entry, sl_distance, side):
    """RR patokan awal: TP1 1:2, TP2 1:3, TP3 1:4"""
    if side == "SELL":
        sl = entry + sl_distance
        tp1 = entry - 2 * sl_distance
        tp2 = entry - 3 * sl_distance
        tp3 = entry - 4 * sl_distance
        invalidasi = f"SELL batal jika breakout jelas di atas EMA50 dengan RSI tembus 55, atau candle M15 tutup solid di atas swing high."
    elif side == "BUY":
        sl = entry - sl_distance
        tp1 = entry + 2 * sl_distance
        tp2 = entry + 3 * sl_distance
        tp3 = entry + 4 * sl_distance
        invalidasi = f"BUY batal jika breakdown jelas di bawah EMA50 dengan RSI tembus 45, atau candle M15 tutup solid di bawah swing low."
    else:
        sl = tp1 = tp2 = tp3 = entry
        invalidasi = "Tidak ada sinyal."
    return sl, tp1, tp2, tp3, invalidasi

def round_to_lot(qty, lot):
    if lot <= 0:
        return qty
    return math.floor(qty / lot) * lot

def hitung_qty_per_coin(balance, risk_pct, entry, sl, spec, leverage=10, min_notional=10):
    """
    QTY PER COIN — bukan patokan BTC.
    spec: {lot, min_qty, ctVal}
    """
    risk_usd = balance * risk_pct / 100
    sl_dist = abs(entry - sl)
    if sl_dist == 0:
        return None
    qty_raw = risk_usd / sl_dist
    qty = round_to_lot(qty_raw, spec["lot"])
    # Min qty
    if qty < spec["min_qty"]:
        qty = spec["min_qty"]
    # Min notional
    notional = qty * entry
    if notional < min_notional:
        qty_min_notional = math.ceil((min_notional / entry) / spec["lot"]) * spec["lot"]
        qty = max(qty, qty_min_notional)
        notional = qty * entry
    margin = notional / leverage if leverage else notional
    risk_aktual = qty * sl_dist
    kontrak = qty / spec["ctVal"] if spec["ctVal"] else 0
    return {
        "qty_raw": qty_raw, "qty_final": qty, "lot": spec["lot"],
        "min_qty": spec["min_qty"], "kontrak": kontrak,
        "notional": notional, "margin": margin,
        "risk_usd_rencana": risk_usd, "risk_aktual": risk_aktual,
        "risk_pct_aktual": risk_aktual / balance * 100 if balance else 0,
        "warning_min_notional": notional < min_notional
    }

def engine_veto(signal_dict):
    """
    ENGINE hanya veto. Tidak boleh ubah entry/sl/tp BOT 1.
    Return True = boleh jalan, False = veto.
    """
    # Contoh veto: confidence terlalu rendah, atau daily loss sudah kena, atau pending limit penuh.
    # Di sini default lolos, veto diatur dari dashboard.
    if signal_dict["side"] == "NETRAL":
        return False, "ENGINE veto: NETRAL"
    return True, "ENGINE lolos"

def sniper_scan_semua_koin(data_25_koin, balance, risk_pct, leverage):
    """
    data_25_koin: list dict per koin {symbol, closes, ema20, ema50, ema100, rsi14, low_range, high_range, change_24h, sl_distance, spec}
    Return list sinyal yang lolos BOT 1 + ENGINE, diurutkan confidence tertinggi.
    """
    cfg = load_config()
    spec_map = {c["symbol"]: c for c in cfg["coins"]}
    hasil = []
    for d in data_25_koin:
        a = analisa_bot1(d["symbol"], d["closes"], d["ema20"], d["ema50"], d["ema100"], d["rsi14"], d["low_range"], d["high_range"], d["change_24h"])
        if a["side"] == "NETRAL":
            continue
        lolos, alasan_engine = engine_veto(a)
        if not lolos:
            continue
        sl, tp1, tp2, tp3, invalidasi = hitung_sl_tp(a["entry"], d["sl_distance"], a["side"])
        spec = spec_map.get(d["symbol"])
        qty = hitung_qty_per_coin(balance, risk_pct, a["entry"], sl, spec, leverage) if spec else None
        hasil.append({
            **a, "sl": sl, "tp1": tp1, "tp2": tp2, "tp3": tp3,
            "invalidasi": invalidasi, "engine": alasan_engine, "qty": qty
        })
    # Sniper: confidence tertinggi dulu
    hasil.sort(key=lambda x: x["confidence"], reverse=True)
    return hasil

def test_patokan_awal():
    """Test patokan awal BTCUSDT — harus persis sama."""
    entry = 59608.00
    sl_dist = 197.26
    sl, tp1, tp2, tp3, _ = hitung_sl_tp(entry, sl_dist, "SELL")
    assert sl == 59805.26, sl
    assert tp1 == 59213.48, tp1
    assert tp2 == 59016.22, tp2
    assert tp3 == 58818.96, tp3
    print("Test patokan awal LOLOS: BTCUSDT SELL 59608 / 59805.26 / 59213.48 / 59016.22 / 58818.96")
    # QTY per coin test PEPE
    qty_pepe = hitung_qty_per_coin(250, 1.0, 0.00001234, 0.00001280, {"lot": 10000, "min_qty": 10000, "ctVal": 100000}, 10)
    print(f"Test PEPE QTY: {qty_pepe}")

if __name__ == "__main__":
    test_patokan_awal()
    print("Bot OKX 5 siap. Isi .env dengan 4 token, lalu jalankan sniper_scan_semua_koin().")
