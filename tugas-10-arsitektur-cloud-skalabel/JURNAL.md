# Jurnal Proses — Tugas 10

# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Bertanggung jawab mengimplementasikan Nginx sebagai Load Balancer untuk aplikasi TicketGo.
- Membuat konfigurasi `upstream` pada `nginx/nginx.conf` yang berisi tiga backend, yaitu `app1`, `app2`, dan `app3`.
- Mengatur `proxy_pass` agar request dari client diteruskan ke backend melalui Nginx.
- Mengalami kendala ketika Docker Engine belum berjalan sehingga Docker Compose tidak dapat dijalankan. Kendala diselesaikan dengan membuka Docker Desktop.
- Melakukan validasi konfigurasi menggunakan `docker compose exec nginx nginx -t`. Hasil validasi menunjukkan konfigurasi berhasil.
- Memahami bahwa Nginx menggunakan algoritma Round Robin secara default untuk mendistribusikan request secara bergantian ke backend.

## Hasil Load Test Horizontal (3 instance)
- Menguji konfigurasi Nginx dengan tiga instance aplikasi.
- Berdasarkan hasil load test sebanyak 300 request dengan concurrency 30, distribusi request adalah:
  - `app1`: 100 request
  - `app2`: 100 request
  - `app3`: 100 request
- Total request berhasil: 300.
- Total error: 0.
- Waktu pengujian: 2,42 detik.
- Hasil menunjukkan bahwa ketiga instance menerima request secara merata.

## Hasil Setelah Scale-up (4 instance)
- Melakukan horizontal scaling dengan menambahkan `app4:8000` ke dalam konfigurasi `upstream` Nginx.
- Memvalidasi konfigurasi menggunakan `nginx -t` dan menerapkan perubahan menggunakan `nginx -s reload`.
- Memastikan request dapat didistribusikan ke empat instance.
- Hasil load test sebanyak 300 request dengan concurrency 30:
  - `app1`: 75 request
  - `app2`: 75 request
  - `app3`: 75 request
  - `app4`: 75 request
- Total request berhasil: 300.
- Total error: 0.
- Waktu pengujian: 2,63 detik.
- Hasil menunjukkan bahwa penambahan instance membuat distribusi beban terbagi ke empat backend secara merata.

## Hasil Vertical Scaling (1 instance besar)
- Latensi/kegagalan dibanding horizontal:
* Diuji oleh Yolanda: 1 instance (2 CPU, 1 GB) vs 4 instance (masing-masing 0,5 CPU, 256 MB), 300 request, concurrency 30, 3 kali, di laptop yang sama.
* Vertical: 0 gagal, durasi 1,50 detik, latensi rata-rata 98,5 ms, p95 218,6 ms.
* Horizontal: 0 gagal, durasi 0,99 detik, latensi rata-rata 91,5 ms, p95 171,9 ms.

## Kontribusi Anggota
* **Glory Leontine:** melengkapi `app/app.py` (membaca `INSTANCE_ID`) dan `docker-compose.yml` (app1 sampai app4 beserta batas resource).
* **Difa Aulia:** konfigurasi Nginx sebagai Load Balancer dan pengujian distribusi beban 3 serta 4 instance.
* **Adisty Fatika Ardani:** melengkapi `load_test.py` (request konkuren dan penghitungan per instance).
* **Yolanda Elva:** skenario dan pengujian vertical scaling, perbandingan dengan horizontal, serta analisis keterbatasan.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Desember 2026 | ChatGPT | Meminta bantuan memahami konfigurasi Nginx Load Balancer, `upstream`, `proxy_pass`, validasi konfigurasi, dan pengujian distribusi request. | Mendapatkan penjelasan mengenai mekanisme Round Robin, konfigurasi Nginx, serta langkah validasi dan reload konfigurasi. | Menggunakan penjelasan sebagai panduan dalam memahami dan mengerjakan konfigurasi. Implementasi dan pengujian dilakukan pada lingkungan Docker lokal. |
