"""
Bot OKX 5 — bridge.py
ATURAN: Semua input .env HANYA dari Dashboard.
Jangan isi manual, jangan hardcode.

Alur:
1. User isi 4 Token di Dashboard (blok paling bawah)
   - API Key OKX
   - Secret Key OKX
   - Passphrase OKX
   - API Token Dashboard
2. Dashboard kirim ke VPS (POST /api/save-env)
3. VPS tulis ke .env (file ini)
4. Bot baca ulang .env tanpa restart

File ini yang dipakai VPS untuk nulis .env dari dashboard.
"""
import os

def save_from_dashboard(api_key, secret_key, passphrase, dashboard_token, vps_host="", vps_user=""):
    # Dipanggil VPS saat dashboard pencet "Simpan 4 Token"
    # Validasi: semua harus dari dashboard, tidak boleh kosong
    if not api_key or not secret_key or not passphrase or not dashboard_token:
        raise ValueError("4 Token harus lengkap dari dashboard")
    content = f"""# Bot OKX 5 — .env — Diisi dari Dashboard, jangan edit manual
OKX_API_KEY={api_key}
OKX_SECRET_KEY={secret_key}
OKX_PASSPHRASE={passphrase}
DASHBOARD_API_TOKEN={dashboard_token}
VPS_HOST={vps_host}
VPS_USER={vps_user}
BOT_OKX_5_MODE=live
"""
    with open(".env", "w") as f:
        f.write(content)
    return True

def load_env():
    # Bot baca dari .env yang sudah diisi dashboard
    return {
        "OKX_API_KEY": os.getenv("OKX_API_KEY", ""),
        "OKX_SECRET_KEY": os.getenv("OKX_SECRET_KEY", ""),
        "OKX_PASSPHRASE": os.getenv("OKX_PASSPHRASE", ""),
        "DASHBOARD_API_TOKEN": os.getenv("DASHBOARD_API_TOKEN", ""),
    }
