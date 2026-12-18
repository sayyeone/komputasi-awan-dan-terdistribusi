# Jurnal Proses — Tugas 13

## Proses audit
- Pelanggaran yang ditemukan pertama kali (Yolanda): `DATABASE_URL` dengan password, `PAYMENT_API_KEY`, `LOG_PATH` ke laptop developer-a, dan `requests` tanpa versi. Yang ditemukan setelah dibaca ulang: URL payment gateway yang hardcoded (baris 23) dan `DATABASE_URL` yang tercetak ke terminal (baris 36). Hasil audit lengkap ada di `AUDIT-YOLANDA.md`.

## Proses perbaikan
- Refactoring `app/fixed_app.py` & `app/requirements.txt` (Adisty): memindahkan `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_GATEWAY_URL` ke environment variable melalui `muat_konfigurasi()` dengan validasi variabel wajib, menyamarkan kredensial DB di output log dengan `ringkas_target_database()`, mengalihkan log dari path lokal `/Users/developer-a/...` ke `stdout` (`logging.StreamHandler`), menambah `timeout=10`, serta mengunci versi `requests==2.32.3` di `app/requirements.txt`.
- Pengujian isolasi & *before-after* (Glory): menguji instalasi `app/requirements.txt` di *virtual environment* bersih (`bukti/isolasi venv.png`), mengonfirmasi `app/bad_app.py` membocorkan password dan gagal `FileNotFoundError` (`bukti/env var belum di set.png`), menguji `app/fixed_app.py` saat env var kosong (`bukti/after tanpa env.png`) maupun lengkap (`bukti/after dengan env.png`), serta memastikan `app/bad_app.py` tetap utuh (`bukti/git diff bad app.png`).
- Laporan audit & integrasi (Difa Auliya): menyusun pemetaan temuan ke perbaikan serta analisis risiko config hardcoded di `AUDIT-TEMPLATE.md`, menambahkan ringkasan eksekutif dan tabel pembagian tugas di `README.md`, serta mengintegrasikan catatan proses di `JURNAL.md`.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Desember 2026 | Gemini | Menanyakan praktik terbaik Twelve-Factor App untuk memvalidasi environment variable wajib, mengarahkan log ke stream `stdout`, dan mencegah password DB tampil di log | Menyarankan pola *fail-fast* saat startup jika variabel kosong, penggunaan `logging.StreamHandler(sys.stdout)`, serta pemisahan bagian host/path URL dari kredensial | Mengimplementasikan `muat_konfigurasi()`, `ringkas_target_database()`, dan logging `stdout` pada `app/fixed_app.py`, mengunci `requests==2.32.3` di `app/requirements.txt`, serta mengujinya secara lokal |
