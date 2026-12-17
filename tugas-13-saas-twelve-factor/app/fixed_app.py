"""
Tugas 13 - Versi Perbaikan Aplikasi Sesuai Prinsip Twelve-Factor App

Perbaikan berdasarkan hasil audit terhadap bad_app.py:
- Factor I (Codebase): tidak ada nilai spesifik environment yang tertanam di kode.
- Factor II (Dependencies): seluruh dependency dideklarasikan & dikunci versinya di requirements.txt.
- Factor III (Config): kredensial dan endpoint dibaca dari environment variable, tanpa path lokal hardcoded,
  serta tidak mencetak password/secret ke terminal maupun log.
"""

import logging
import os
import sys
from urllib.parse import urlsplit

import requests

# Arahkan log ke stdout (event stream) agar tidak bergantung pada path file lokal developer
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("foodgo")

REQUIRED_ENV_VARS = (
    "DATABASE_URL",
    "PAYMENT_API_KEY",
    "PAYMENT_GATEWAY_URL",
)


def muat_konfigurasi() -> dict:
    """Ambil dan validasi seluruh konfigurasi wajib dari environment variable."""
    belum_diset = [nama for nama in REQUIRED_ENV_VARS if not os.environ.get(nama)]
    if belum_diset:
        daftar = ", ".join(belum_diset)
        raise RuntimeError(
            f"Konfigurasi environment variable wajib belum di-set: {daftar}"
        )

    return {
        "database_url": os.environ["DATABASE_URL"],
        "payment_api_key": os.environ["PAYMENT_API_KEY"],
        "payment_gateway_url": os.environ["PAYMENT_GATEWAY_URL"],
    }


def ringkas_target_database(database_url: str) -> str:
    """Tampilkan host dan nama database tanpa membocorkan username/password ke log."""
    parsed = urlsplit(database_url)
    host = parsed.hostname or "unknown-host"
    port = f":{parsed.port}" if parsed.port else ""
    db_name = parsed.path.lstrip("/") or "unknown-db"
    scheme = parsed.scheme or "db"
    return f"{scheme}://{host}{port}/{db_name}"


def kirim_notifikasi_pembayaran(config: dict, user_id: str, jumlah: int) -> int:
    """Kirim notifikasi ke payment gateway eksternal menggunakan konfigurasi dari environment."""
    response = requests.post(
        config["payment_gateway_url"],
        headers={"Authorization": f"Bearer {config['payment_api_key']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=10,
    )
    return response.status_code


def catat_log(pesan: str) -> None:
    """Catat pesan aplikasi ke stdout melalui logger standar."""
    logger.info(pesan)


if __name__ == "__main__":
    try:
        konfigurasi = muat_konfigurasi()
    except RuntimeError as err:
        logger.error("%s", err)
        sys.exit(1)

    target_db = ringkas_target_database(konfigurasi["database_url"])
    catat_log(f"Menghubungkan ke database: {target_db}")
    catat_log("Aplikasi dimulai")
