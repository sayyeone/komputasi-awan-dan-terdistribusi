# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Dikerjakan oleh: Difa Auliya
- Bertanggung jawab mengimplementasikan Nginx sebagai Load Balancer untuk aplikasi TicketGo.
- Membuat konfigurasi `upstream` pada `nginx/nginx.conf` yang berisi tiga backend, yaitu `app1`, `app2`, dan `app3`.
- Mengatur `proxy_pass` agar request dari client diteruskan ke backend melalui Nginx.
- Mengalami kendala ketika Docker Engine belum berjalan sehingga Docker Compose tidak dapat dijalankan. Kendala diselesaikan dengan membuka Docker Desktop.
- Melakukan validasi konfigurasi menggunakan `docker compose exec nginx nginx -t`. Hasil validasi menunjukkan konfigurasi berhasil.
- Memahami bahwa Nginx menggunakan algoritma Round Robin secara default untuk mendistribusikan request secara bergantian ke backend.

## Hasil Load Test Horizontal (3 instance)
- Diuji oleh: Difa Auliya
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
- Dikerjakan dan diuji oleh: Difa Auliya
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

## Hasil Skenario Satu Instance Dimatikan Saat Load Test
- Diuji oleh Adisty: menjalankan `load_test.py` (300 request, concurrency 30) pada 4 instance aktif (`app1`, `app2`, `app3`, `app4`), lalu mematikan `app2` di tengah proses menggunakan `docker compose kill app2` (`Exited (137)`).
- Hasil distribusi request:
  - `app3`: 93 request
  - `app4`: 93 request
  - `app1`: 92 request
  - `app2`: 22 request (sebelum container berhenti)
- Total request berhasil: 300, total error: 0, durasi: 0,91 detik (bukti: `bukti/uji-instance-mati.png`).
- Analisis pengamatan: ketika `app2` mati mendadak di tengah pengujian, Nginx mendeteksi koneksi backend gagal dan secara otomatis meneruskan percobaan request ke upstream lain yang masih sehat (`proxy_next_upstream`), sehingga sisa 278 request terbagi rata ke `app1`, `app3`, dan `app4` tanpa error di sisi client.

## Kontribusi Anggota
* **Glory Leontine:** melengkapi `app/app.py` (membaca `INSTANCE_ID`) dan `docker-compose.yml` (app1 sampai app4 beserta batas resource).
* **Difa Auliya:** konfigurasi Nginx sebagai Load Balancer dan pengujian distribusi beban 3 serta 4 instance.
* **Adisty Fatika Ardani:** melengkapi `load_test.py` serta menjalankan pengujian skenario satu instance dimatikan di tengah load test beserta dokumentasi buktinya.
* **Yolanda Elva:** skenario dan pengujian vertical scaling, perbandingan dengan horizontal, serta analisis keterbatasan.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 17 Desember 2026 | ChatGPT | Meminta bantuan memahami konfigurasi Nginx Load Balancer, `upstream`, `proxy_pass`, validasi konfigurasi, dan pengujian distribusi request. | Mendapatkan penjelasan mengenai mekanisme Round Robin, konfigurasi Nginx, serta langkah validasi dan reload konfigurasi. | Menggunakan penjelasan sebagai panduan dalam memahami dan mengerjakan konfigurasi. Implementasi dan pengujian dilakukan pada lingkungan Docker lokal. |
| 17 Desember 2026 | Gemini | Menanyakan cara mensimulasikan kegagalan salah satu container backend tepat di tengah eksekusi load test singkat serta perilaku default failover Nginx | Menjelaskan perbedaan `docker compose stop` vs `kill` untuk simulasi crash mendadak serta mekanisme `proxy_next_upstream` pada Nginx saat koneksi backend putus | Menjalankan sendiri pengujian mematikan `app2` di tengah 300 request pada Docker lokal, mengambil bukti terminal `docker compose ps -a`, dan menuliskan analisis hasilnya di `README.md` serta `JURNAL.md` |
