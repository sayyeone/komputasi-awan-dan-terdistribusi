# Jurnal Proses — Tugas 12

## Platform PaaS dipilih (Difa Auliya)
- **Nama platform:** PythonAnywhere (Free Tier *Beginner*).
- **Alasan:** Gratis tanpa memerlukan kartu kredit/debit, menyediakan runtime Python 3.13, dukungan WSGI untuk aplikasi Flask, serta URL publik HTTPS otomatis (`https://dippy.pythonanywhere.com`).

## Langkah Konfigurasi di Dashboard (Difa Auliya)
1. Membuat akun *Beginner* (free tier) di PythonAnywhere dengan username `dippy`.
2. Membuka **Consoles → Bash**, melakukan `git clone https://github.com/sayyeone/komputasi-awan-dan-terdistribusi.git`, memeriksa versi Python (`Python 3.13.1`), membuat dan mengaktifkan virtual environment (`python3 -m venv ~/venv` dan `source ~/venv/bin/activate`), lalu menginstal dependensi di folder `tugas-12-implementasi-paas/app` dengan `pip install -r requirements.txt` (`flask==3.0.3`, `gunicorn==22.0.0`) — bukti: `bukti/bash-console-pipinstall-r.png`.
3. Membuka tab **Web → Add a new web app → Manual configuration → Python 3.13**.
4. Mengatur konfigurasi aplikasi di halaman **Web** — bukti: `bukti/konfigurasi-sourcecode-virtualenv.png`:
   - **Source code:** `/home/dippy/komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app`
   - **Virtualenv:** `/home/dippy/venv`
5. Mengedit **WSGI configuration file** (`/var/www/dippy_pythonanywhere_com_wsgi.py`) agar menambahkan path folder `app` ke `sys.path` dan mengimpor objek Flask (`from app import app as application`), lalu menyimpannya — bukti: `bukti/WSGI-configuration.png`.
6. Menekan tombol **Reload `dippy.pythonanywhere.com`** di tab **Web** hingga aplikasi aktif dan dapat diakses melalui HTTPS.

## Kendala saat deploy (Difa Auliya)
- Awalnya mencoba deploy menggunakan **Render**, namun saat menekan tombol *Deploy* platform meminta verifikasi *Add Card*. Sesuai aturan tugas tanpa kartu kredit, proses di Render dibatalkan dan dialihkan ke **PythonAnywhere** (*Beginner* free tier).
- Saat menginstal dependensi di Bash console PythonAnywhere, perintah `pip install -r`, `Permission denied` karena saat menulis path `requirements.txt` tidak mencantumkan `pip install -r`. Masalah diselesaikan dengan berpindah direktori (`cd ~/komputasi-awan-dan-terdistribusi/tugas-12-implementasi-paas/app`) lalu menjalankan `pip install -r requirements.txt` hingga seluruh paket terpasang.

## Link aplikasi aktif
- Halaman utama: `https://dippy.pythonanywhere.com/` (menampilkan `Info Kelompok - Awan Wawan | Waktu sekarang: ...` dalam zona waktu UTC server)
- Endpoint health check: `https://dippy.pythonanywhere.com/health` (mengembalikan JSON `{"status": "ok", "timestamp": "..."}`)

## Pengujian Aplikasi Live (Yolanda)
* Menguji `https://dippy.pythonanywhere.com/` dan `/health` dari browser dan `curl`. Keduanya mengembalikan 200 OK lewat HTTPS.
* `/` menampilkan info kelompok dan waktu server, sedangkan `/health` mengembalikan JSON `{"status":"ok","timestamp":...}`.
* Menyimpan bukti (`live-root.png`, `live-health.png`, `live-curl.png`) ke folder `bukti/`.
* Bukti log ada di `bukti/server.log.jpeg` dan `bukti/error.log.jpeg`. Log error menunjukkan `IndentationError: unexpected indent` pada file WSGI saat deploy awal (17:16–17:20), yang kemudian diperbaiki hingga aplikasi live.

## Kontribusi Anggota
* **Glory Leontine:** melengkapi `app/app.py` (endpoint `/` dan `/health`), `app/requirements.txt`, serta pengujian lokal beserta buktinya.
* **Difa Auliya:** melakukan konfigurasi dan deployment aplikasi Flask ke PythonAnywhere (*virtualenv*, WSGI, reload) serta mendokumentasikan langkah dan kendala deploy.
* **Yolanda Elva:** menguji endpoint aplikasi yang sudah live melalui browser dan `curl`, memeriksa log server/error, serta mendokumentasikan hasil pengujian.
* **Adisty Fatika Ardani:** menyusun analisis perbandingan tanggung jawab PaaS vs IaaS (*Shared Responsibility* dan keterbatasan library OS khusus) di `README.md` serta mengintegrasikan `JURNAL.md`.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 18 Desember 2026 | Gemini | Meminta kerangka lapisan *Shared Responsibility Model* untuk membandingkan PaaS dengan IaaS serta contoh skenario ketergantungan library level OS | Memberikan struktur lapisan infrastruktur hingga aplikasi serta contoh kebutuhan akses `root` / binary sistem yang tidak tersedia di PaaS | Ditulis ulang dan dikaitkan langsung dengan pengalaman deploy Flask kelompok di PythonAnywhere (`dippy.pythonanywhere.com`, konfigurasi WSGI) dibandingkan container Ubuntu `cron` + `rsync` pada Tugas 11 |

