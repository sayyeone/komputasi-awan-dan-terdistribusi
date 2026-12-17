# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
Skenario ini termasuk **IaaS** karena kita mengelola sendiri hampir semua lapisan dari OS ke atas:
* **OS:** Dikelola pengguna (memilih `ubuntu:22.04`, `apt-get install`, dan mengatur `TZ=Asia/Jakarta`).
* **Runtime & tools:** Dikelola pengguna (menginstal `cron`, `rsync`, `curl`, dll.).
* **Aplikasi/script:** Dikelola pengguna (menulis dan menjalankan `provision.sh` serta `backup.sh`).
* **Infrastruktur fisik & virtualisasi:** Dikelola penyedia.
Pada **PaaS**, OS dan runtime sudah diurus penyedia (pengguna hanya mengurus aplikasi). Pada **SaaS**, semua lapisan termasuk aplikasi diurus penyedia.

2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
* **Isolasi kernel:** Docker container berbagi kernel Linux dengan host OS, sedangkan VM punya kernel sendiri yang terisolasi penuh lewat *hypervisor*.
* **Overhead:** Container lebih ringan dan *startup* cepat (hitungan detik) karena tidak memvirtualisasi hardware. VM lebih berat dan *startup* lebih lama karena menjalankan OS penuh beserta kernelnya sendiri.
* **Use case:** Container cocok untuk aplikasi ringan, *microservices*, dan simulasi cepat. VM cocok untuk kebutuhan isolasi keamanan penuh atau menjalankan OS yang berbeda dari host.
* **Kapan Docker tidak cukup mewakili IaaS asli:** Saat perusahaan membutuhkan **kernel Linux custom** (mis. modul/driver khusus) atau **OS berbeda dari host** (mis. menjalankan Windows di atas host Linux), karena container tidak punya kernel sendiri yang terpisah dari host.

3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?
* **Instance:** **AWS EC2 `t2.micro`** (1 vCPU, 1 GB RAM) atau **`t3.micro`** (2 vCPU burstable, 1 GB RAM) dengan storage EBS 8–20 GB sudah cukup untuk menjalankan `cron` dan `rsync`.
* **Estimasi biaya di luar Free Tier:**
  * Compute (`t2.micro`/`t3.micro`): sekitar **US$8,50 – US$9,60/bulan** (jika menyala 24/7).
  * Storage (EBS gp3 20 GB): sekitar **US$1,92/bulan**.
  * **Total kasar:** sekitar **US$10 – US$12/bulan** (belum termasuk pajak dan *data transfer* keluar jika ada).



## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Skenario Otomasi: Backup Terjadwal (Yolanda Elva Angelica)

Saat container menyala, `provision.sh` berjalan otomatis (simulasi user data script pada VM):

1. Membuat folder data, folder backup, dan file log.
2. Membuat data pesanan contoh.
3. Membuat `backup.sh`, yang menyalin data dengan `rsync` ke folder bernama tanggal dan jam, mencatat log, serta menyimpan 5 backup terbaru.
4. Mendaftarkan jadwal `cron` tiap 1 menit (interval pendek agar mudah diuji).
5. Menjalankan backup pertama.
6. Menyalakan `cron`.
7. Membuka shell atau menjalankan perintah container.

## Hasil Pengujian (Difa Auliya)

Pengujian dilakukan dengan menjalankan image `foodgo-custom-vm` pada Docker lokal untuk memastikan `provision.sh`, layanan `cron`, penyalinan data dengan `rsync`, dan pencatatan log benar-benar berjalan otomatis saat container dinyalakan.

1. **Pengujian interaktif (`bukti/pengujian-dipi.png`):**
   - Container dijalankan dengan `docker run --rm -it --name uji-dipi foodgo-custom-vm`. Begitu menyala, `provision.sh` langsung tereksekusi (`[provision] Mulai...` hingga `[provision] Selesai. Log: /var/log/foodgo-backup.log`).
   - Pengecekan `ps aux | grep cron` menunjukkan layanan `cron` aktif berjalan (PID 22).
   - Di `/opt/foodgo/backup` dan `/var/log/foodgo-backup.log`, tercatat 3 backup berurutan: `20261217-223825` (saat startup), `20261217-223901`, dan `20261217-224001` WIB (tiap 1 menit dari `cron`).
   - Pengecekan `head -n 5 /opt/foodgo/backup/*/orders.csv` memastikan isi file (`order-001,nasi goreng,25000`) tersalin utuh pada ketiga folder backup.

2. **Pengujian dan penyimpanan log terminal (`bukti/hasil-pengujian-dipi.txt`):**
   - Container dijalankan di background (`uji-log`), lalu output startup, proses `cron` (PID 22), daftar folder backup, isi `/var/log/foodgo-backup.log`, dan isi `orders.csv` disimpan ke `bukti/hasil-pengujian-dipi.txt`.
   - Backup berjalan otomatis sejak startup (`23:04:40`) dan berlanjut tiap menit pada `23:05:01`, `23:06:01`, `23:07:01`, hingga `23:08:01` WIB dengan isi `orders.csv` yang tetap utuh di tiap folder.

Dari kedua pengujian tersebut, otomasi backup terjadwal terbukti berjalan otomatis sejak container menyala tanpa intervensi manual.

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).
