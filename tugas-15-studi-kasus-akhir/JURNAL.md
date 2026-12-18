# Jurnal Proses — Tugas 15

## Pemilihan konsep integrasi
- Konsep dari Tugas 1-7 yang diintegrasikan & alasannya: Kelompok mengintegrasikan **Message Queue dan Asynchronous Decoupling (RabbitMQ — Tugas 4)** serta **Multithreading** ke dalam infrastruktur container Docker dan penyimpanan objek MinIO (S3-compatible). Pemilihan ini bertujuan agar sensor dapat mengirim data secara bersamaan dan tetap berjalan normal meskipun layanan pemrosesan (`consumer_to_storage.py`) atau penyimpanan sedang sibuk, *restart*, atau mengalami gangguan. Keandalan data diperkuat dengan `durable=True`, pesan persisten (`delivery_mode=2`), dan *manual acknowledgement* (`ch.basic_ack`) setelah objek tersimpan di MinIO.

## Kendala end-to-end (Difa Auliya)
- Saat menjalankan `docker compose up -d`, terjadi error `pull access denied for minio/minio` karena image `minio/minio` di Docker Hub sudah tidak tersedia secara publik, sehingga proses pull `rabbitmq:3-management` ikut terhenti. Kendala diselesaikan dengan mengganti image MinIO pada `docker-compose.yml` menjadi `cgr.dev/chainguard/minio:latest`, lalu menjalankan ulang `docker compose up -d` hingga RabbitMQ (`:5672`, `:15672`) dan MinIO (`:9000`, `:9001`) berjalan normal.

## Skenario gangguan (consumer mati lalu nyala lagi) (Difa Auliya)
- Hasil pengamatan:
  1. **Normal:** `consumer_to_storage.py` dan `sensor_publisher.py` dijalankan bersamaan di 2 terminal (`bukti/LogTerminal.png`), data dari ketiga sensor langsung masuk ke bucket `smart-city-data` di MinIO.
  2. **Gangguan:** `consumer_to_storage.py` dimatikan (`Ctrl + C`) sementara `sensor_publisher.py` terus mengirim data. Pada dashboard RabbitMQ (`bukti/RabbitMQ.png`), terlihat durable queue `data_sensor` menampung **31 pesan `Ready`** (`incoming: 0.80/s`, `deliver/get: 0.00/s`, `ack: 0.00/s`) tanpa ada pesan yang hilang atau error di sisi publisher.
  3. **Pemulihan:** Saat `consumer_to_storage.py` dinyalakan lagi, seluruh pesan yang tertahan langsung dikonsumsi hingga `Ready` kembali ke `0`, dan pada dashboard MinIO (`bukti/MinIO-setelahpemulihan.png`) jumlah object bertambah menjadi **44 Objects (`4.5 KiB`)** yang tersebar di folder `sensor-lampu-01`, `sensor-parkir-01`, dan `sensor-udara-01`.
  4. **Video demo:** [Google Drive](https://drive.google.com/drive/folders/18dEaNp3nKy-O2hkDGii73oe6CTLqSoQd).

## Refleksi Akhir Semester
- Bagian tersulit sepanjang semester: Bagian tersulit sepanjang semester ini menurut kami adalah saat harus menggabungkan semua materi yang sebelumnya terpisah menjadi satu sistem utuh di dalam Docker. Selain memastikan sistemnya jalan, kami juga perlu teliti menjaga pengaturan file, keamanan password atau API key, serta pembagian kerja di Git supaya tidak bentrok satu sama lain.
- Bagaimana 15 tugas saling terhubung (dari sudut pandang kelompok kami): Dari sudut pandang kelompok kami, ke-15 tugas ini alurnya nyambung dan bertahap. Di awal (Tugas 1–2) kami belajar mengenali masalah umum dan merancang arsitektur, lalu di Tugas 3–7 fokus ke cara kerja sistem terdistribusi di dalam kode, mulai dari multithreading, komunikasi lewat message queue, sampai koordinasi dan konsistensi data. Lanjut ke Tugas 9–14, fokusnya bergeser ke sisi cloud dan pengelolaan aplikasinya, seperti scaling dengan Docker dan Nginx, IaaS/PaaS, environment variable, hingga keamanan dengan GitHub Secrets. Semua materi itu akhirnya bertemu di Tugas 15 saat kami menggabungkan multithreading dan RabbitMQ di dalam Docker untuk mengirim data sensor ke MinIO.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-17 | Gemini | Menanyakan konsep pengiriman pesan persisten ke RabbitMQ dari beberapa thread Python agar aman dan tidak hilang saat consumer sedang mati | Menjelaskan bahwa setiap thread sebaiknya memiliki koneksi/channel `pika` tersendiri, antrean dideklarasikan `durable=True`, dan properti pesan diset `delivery_mode=2` | Mengimplementasikan koneksi per-thread sensor, fungsi nilai simulasi tiga tipe sensor, dan pengiriman JSON persisten pada `sensors/sensor_publisher.py` |
| 2026-12-18 | Gemini | Meminta outline struktur laporan akhir, poin-poin analisis konsep Message Queue & Multithreading, serta contoh sintaks dasar diagram alur Mermaid untuk Tugas 15 | Memberikan kerangka bagian laporan (`Arsitektur Final`, `Analisis Pemilihan Konsep`, `Refleksi`), referensi alur `flowchart LR` Mermaid, dan poin-poin yang perlu dibahas pada jurnal | Seluruh teks analisis dan refleksi ditulis ulang dengan bahasa formal sendiri sesuai pemahaman kelompok; diagram Mermaid disesuaikan dengan nama file/queue/bucket di repo dan dicek manual via Markdown Preview di VS Code |
