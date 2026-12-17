# Audit bad_app.py (Yolanda)

| Factor | Baris | Temuan | Risiko | Saran perbaikan |
|---|---|---|---|---|
| I. Codebase | 14, 15, 17 | Nilai khusus satu environment tertanam di kode | Perlu edit kode tiap pindah environment | Satu kode, konfigurasi dipisah |
| II. Dependencies | 12 | `requests` tanpa deklarasi dan kunci versi | Gagal jalan atau beda perilaku di mesin lain | `requirements.txt` dengan versi `==` |
| III. Config | 14 | `DATABASE_URL` berisi password | Password bocor | Environment variable |
| III. Config | 15 | `PAYMENT_API_KEY` hardcoded | API key bocor | Environment variable, ganti key lama jika asli |
| III. Config | 17 | `LOG_PATH` ke laptop developer-a | Error di komputer lain | Log ke stdout |
| III. Config | 23 | URL payment gateway hardcoded | Tidak bisa ganti sandbox/produksi | Environment variable |

**Temuan tambahan:** baris 36 mencetak `DATABASE_URL`, sehingga password tampil di terminal atau log.
