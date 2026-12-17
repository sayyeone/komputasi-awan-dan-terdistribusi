# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
* Skenario dipilih & alasan: Backup terjadwal. Data pesanan perlu disalin rutin, dan skenario ini bisa dibuat dengan cron dan rsync serta mudah dibuktikan lewat log dan folder backup.

## Kendala saat build/run
* Build pertama gagal (exit code 100) karena Dockerfile masih template dengan placeholder __ISI_PACKAGE_YANG_DIBUTUHKAN__. Setelah memakai Dockerfile berisi paket cron dan rsync, build berhasil.

## Bukti otomasi berjalan
* Ringkasan hasil (detail lengkap di folder bukti/): provision.sh berjalan otomatis saat container menyala. Backup pertama dibuat pukul 07:54, lalu cron membuat backup pada 07:55 dan 07:56.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-17 | Gemini | Meminta *outline* poin analisis IaaS vs PaaS/SaaS, perbandingan Docker vs VM, dan estimasi biaya AWS EC2 | Memberikan kerangka pembagian tanggung jawab cloud, perbandingan isolasi kernel vs *hypervisor*, serta saran tipe instance (`t2.micro`/`t3.micro`) | Disusun dan dirangkum dengan kalimat sendiri menyesuaikan skenario backup terjadwal `cron` + `rsync` pada `README.md` |

