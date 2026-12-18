# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
* Skenario dipilih & alasan: Backup terjadwal. Data pesanan perlu disalin rutin, dan skenario ini bisa dibuat dengan cron dan rsync serta mudah dibuktikan lewat log dan folder backup.

## Kendala saat build/run
* Build pertama gagal (exit code 100) karena Dockerfile masih template dengan placeholder __ISI_PACKAGE_YANG_DIBUTUHKAN__. Setelah memakai Dockerfile berisi paket cron dan rsync, build berhasil.

## Bukti otomasi berjalan
* Ringkasan hasil (detail lengkap di folder bukti/): provision.sh berjalan otomatis saat container menyala. Backup pertama dibuat pukul 07:54, lalu cron membuat backup pada 07:55 dan 07:56.
* Pada pengujian interaktif (`bukti/pengujian-dipi.png`), `provision.sh` otomatis jalan saat startup (`22:38:25`), `cron` aktif (PID 22), backup periodik berjalan pada `22:39:01` dan `22:40:01` WIB, serta isi `orders.csv` utuh di ketiga folder. Pada pengujian log terminal (`bukti/hasil-pengujian-dipi.txt`), backup tercatat berurutan dari `23:04:40` hingga `23:08:01` WIB.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-17 | Gemini | Menanyakan paket dasar yang perlu dipasang pada image Ubuntu penuh untuk mendukung penjadwalan otomasi serta pencegahan kendala *line ending* CRLF dari Windows | Menyarankan penggunaan `DEBIAN_FRONTEND=noninteractive`, pengaturan zona waktu `tzdata`, paket `cron`/`rsync`/`curl`, dan normalisasi CRLF sebelum eksekusi entrypoint | Menyusun `Dockerfile` berbasis `ubuntu:22.04` dan menguji proses `docker build` serta *startup* `provision.sh` secara langsung di Docker Desktop lokal |
| 2026-12-17 | Gemini | Meminta *outline* poin analisis IaaS vs PaaS/SaaS, perbandingan Docker vs VM, dan estimasi biaya AWS EC2 | Memberikan kerangka pembagian tanggung jawab cloud, perbandingan isolasi kernel vs *hypervisor*, serta saran tipe instance (`t2.micro`/`t3.micro`) | Disusun dan dirangkum dengan kalimat sendiri menyesuaikan skenario backup terjadwal `cron` + `rsync` pada `README.md` |

