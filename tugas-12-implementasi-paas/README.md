# Tugas 12 (Pekan 12) — Implementasi PaaS

**Materi terkait:** Platform as a Service (PaaS).

## Studi Kasus

Pengembang FoodGo ingin fokus menulis **kode aplikasi Python** tanpa mau mengurus sistem operasi server, *patching* keamanan, atau konfigurasi web server — inilah nilai jual utama PaaS dibanding IaaS (Tugas 11).

## Catatan Biaya (Baca Sebelum Mulai)

Berbeda dari tugas lain di repo ini, tugas ini **memang perlu mendaftar akun** di penyedia PaaS — tapi tetap **gratis, tanpa tagihan**, selama kalian pakai tingkatan *free tier* dan tidak memasukkan data kartu pembayaran ke fitur berbayar. Rekomendasi platform yang **tidak meminta kartu kredit sama sekali** untuk tier gratis:

- **[Render](https://render.com/)** — free tier "Web Service", cukup daftar pakai akun GitHub, tidak perlu kartu kredit.
- **[PythonAnywhere](https://www.pythonanywhere.com/)** — free tier "Beginner", tidak perlu kartu kredit.

Jika kelompok kalian ingin coba platform lain (Railway, Fly.io, dll.) yang mungkin meminta verifikasi kartu, itu **pilihan opsional dan risiko kalian sendiri** — pastikan paham batas *free tier*-nya dan set budget alert, jangan sampai tertagih. Dosen **tidak mewajibkan** platform yang meminta kartu kredit.

## Tugas Kelompok

1. Gunakan skeleton aplikasi web sederhana di `app/app.py` (Flask) — lengkapi TODO agar aplikasi menampilkan info dasar (mis. nama kelompok, waktu server, dan endpoint `/health`).
2. **Uji lokal dulu** sebelum deploy:
   ```bash
   cd app
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python3 app.py
   # buka http://localhost:5000
   ```
3. Deploy ke platform PaaS pilihan kalian (ikuti tutorial resmi platform tsb — umumnya: hubungkan repo GitHub kalian, platform otomatis build & jalankan tanpa kalian mengatur OS/web server).
4. Catat **link aplikasi yang aktif** (URL publik) di `README.md`.
5. Tulis analisis: apa saja yang **tidak perlu kalian urus sendiri** dibanding jika ini dideploy manual sebagai IaaS di Tugas 11 (mis. OS patching, instalasi web server, konfigurasi port, TLS/HTTPS otomatis).

## Analisis yang Wajib Ditulis di `README.md`

1. Link aplikasi yang aktif + screenshot aplikasi diakses dari browser.
2. Tabel perbandingan **tanggung jawab kalian vs tanggung jawab platform** (kaitkan ke *Shared Responsibility* yang akan dibahas lebih dalam di Tugas 14).
3. Apa yang terjadi jika aplikasi kalian butuh **library sistem operasi khusus** yang tidak didukung platform PaaS (mis. driver khusus) — jelaskan kapan justru IaaS/kontainer custom (Tugas 11) lebih tepat dibanding PaaS.

## Link Aplikasi Aktif dan Hasil Pengujian (Yolanda)

URL aplikasi: https://dippy.pythonanywhere.com

| Endpoint | Hasil |
|---|---|
| `/` | Menampilkan info kelompok dan waktu server |
| `/health` | Mengembalikan JSON `{"status":"ok","timestamp":...}` |

Kedua endpoint diuji dari browser dan `curl` lewat HTTPS, dan keduanya mengembalikan status 200 OK. Screenshot ada di folder `bukti/`: `live-root.png`, `live-health.png`, dan `live-curl.png`. Bukti log server dan error ada di `server.log.jpeg` dan `error.log.jpeg`.

## Analisis Tanggung Jawab PaaS vs IaaS (Adisty Fatika Ardani)

### 1. Hal yang Tidak Perlu Diurus Sendiri di PaaS Dibanding IaaS (Tugas 11)

Dibandingkan simulasi IaaS pada Tugas 11 (di mana kita harus membangun lingkungan dari `ubuntu:22.04` ke atas), saat mendeploy `app/app.py` ke **PythonAnywhere** beberapa lapisan infrastruktur tidak perlu lagi dikelola sendiri oleh developer:

- **Instalasi OS dan *Security Patching*:** Pada Tugas 11, kita harus menyiapkan OS dasar, menjalankan `apt-get update`, mengatur zona waktu (`TZ=Asia/Jakarta`), dan bertanggung jawab memperbarui paket sistem yang rentan. Di PythonAnywhere, sistem operasi Linux, kernel, dan *patching* keamanan OS dikelola sepenuhnya oleh penyedia platform.
- **Instalasi dan Manajemen Web Server / Proses WSGI:** Jika aplikasi Flask dideploy di VM IaaS, kita harus menginstal Nginx sebagai *reverse proxy*, menjalankan `gunicorn` sebagai service `systemd` agar otomatis hidup saat server *reboot* atau aplikasi *crash*, serta mengatur komunikasi antar-prosesnya. Di PythonAnywhere, web server dan manajemen worker WSGI sudah tersedia — kita cukup mengarahkan file konfigurasi `/var/www/dippy_pythonanywhere_com_wsgi.py` ke objek `app` Flask lalu menekan tombol **Reload**.
- **Konfigurasi Port, Firewall, dan Domain:** Di IaaS, pengguna wajib mengatur *security group*/firewall (membuka port 80 dan 443), memetakan port internal `5000`, serta mengarahkan DNS ke IP publik VM. Di PythonAnywhere, routing port dan subdomain publik (`dippy.pythonanywhere.com`) langsung disiapkan otomatis oleh platform.
- **Penyediaan Sertifikat TLS/HTTPS Otomatis:** Di IaaS, developer harus memasang dan memperbarui sertifikat TLS secara berkala (misalnya memakai Certbot / Let's Encrypt dan jadwal `cron`). Di PythonAnywhere, endpoint `https://dippy.pythonanywhere.com/` dan `/health` langsung terenkripsi HTTPS secara otomatis tanpa konfigurasi sertifikat manual.

### 2. Tabel Perbandingan Tanggung Jawab Developer vs Platform PaaS (*Shared Responsibility*)

Dalam kerangka *Shared Responsibility Model* (yang dibahas lebih lanjut pada Tugas 14), model PaaS menggeser batas tanggung jawab penyedia jauh lebih tinggi dibandingkan IaaS:

| Lapisan Sistem | Tanggung Jawab Platform PaaS (PythonAnywhere) | Tanggung Jawab Developer (Kelompok) | Perbandingan pada Model IaaS (Tugas 11) |
|---|---|---|---|
| **Infrastruktur Fisik, Jaringan, & Virtualisasi** | Mengelola pusat data, server fisik, penyimpanan, jaringan inti, dan *hypervisor*. | Tidak mengelola sama sekali. | Sama-sama dikelola penyedia cloud. |
| **Sistem Operasi & Kernel** | Memasang OS Linux, konfigurasi kernel, serta *OS security patching* rutin. | Tidak memiliki akses `root`/`sudo` dan tidak mengurus patch OS. | **Dikelola developer** (memilih `ubuntu:22.04`, update paket OS, konfigurasi sistem). |
| **Web Server, Routing Port, & TLS/HTTPS** | Menjalankan web server, worker WSGI, routing port publik, dan sertifikat HTTPS otomatis. | Hanya menghubungkan entry point Flask pada file konfigurasi WSGI dan menekan *Reload*. | **Dikelola developer** (instalasi Nginx, service `systemd`, firewall port, dan SSL/TLS). |
| **Runtime Bahasa & Dependensi** | Menyediakan pilihan runtime siap pakai (mis. `Python 3.13` yang kami gunakan). | Memilih versi Python, membuat `virtualenv` (`~/venv`), serta mengunci dan memperbarui paket di `requirements.txt` (`flask==3.0.3`). | **Dikelola penuh oleh developer** (instalasi runtime Python dari paket OS hingga library). |
| **Kode Aplikasi, Konfigurasi, & Data** | Menyediakan lingkungan eksekusi dan konsol log (`server.log`, `error.log`). | Menulis logika `app/app.py` (`/` dan `/health`), memastikan tidak ada kredensial bocor di kode, menjaga konfigurasi akses, serta mengelola data aplikasi. | **Dikelola penuh oleh developer.** |

Artinya, meskipun PythonAnywhere menjamin keamanan platform (*security of the platform*), developer **tetap bertanggung jawab penuh** atas keamanan di tingkat aplikasi (*security in the platform*): mulai dari celah pada kode Flask, kerentanan versi library di `requirements.txt` yang kedaluwarsa, hingga kebocoran API key jika ditulis *hardcoded* di repositori.

### 3. Kasus Kebutuhan Library OS / Driver Khusus dan Kapan IaaS Lebih Tepat

**Apa yang terjadi jika aplikasi membutuhkan library OS atau driver khusus di PaaS?**
Pada platform PaaS seperti PythonAnywhere, akun pengguna berjalan di lingkungan terbatas tanpa hak akses `root` (`sudo apt-get install` akan ditolak dengan *permission denied*). Jika aplikasi FoodGo membutuhkan pustaka tingkat sistem operasi yang belum terpasang di image bawaan platform — misalnya binary `tesseract-ocr` untuk membaca foto struk, pustaka C khusus untuk pemrosesan dokumen/video (`wkhtmltopdf` atau build khusus `ffmpeg`), driver ODBC database tertentu, maupun driver GPU/CUDA untuk *machine learning* — maka aplikasi akan gagal saat proses *build* atau mengalami *runtime error* (*missing shared object `.so`*), dan developer tidak bisa menginstalnya sendiri.

**Kapan IaaS atau Kontainer Kustom (Tugas 11) lebih tepat dibanding PaaS?**
1. **Kebutuhan paket OS, binary sistem, atau driver khusus:** Ketika aplikasi bergantung pada paket Linux level OS (`apt-get`), kompilasi library native khusus, modul kernel, atau akses perangkat keras seperti GPU.
2. **Otomasi sistem dan proses latar belakang non-web:** Ketika beban kerja berupa daemon terjadwal tingkat OS (seperti `cron` + `rsync` pada Tugas 11), protokol jaringan non-HTTP (TCP/UDP khusus), atau message broker mandiri.
3. **Kontrol penuh atas arsitektur dan kepatuhan keamanan:** Ketika organisasi membutuhkan *hardening* OS kustom, pengaturan *reverse proxy*/firewall spesifik (seperti tuning Nginx pada Tugas 10), atau isolasi lingkungan yang tidak bisa dipenuhi oleh lingkungan *shared runtime* PaaS.

## Struktur Submission

```
tugas-12-implementasi-paas/
├── README.md      # Link aplikasi aktif + analisis
├── JURNAL.md       # Kendala saat deploy (error build, dsb)
├── app/
│   ├── app.py
│   └── requirements.txt
└── bukti/          # Screenshot aplikasi live + dashboard platform PaaS
```

## Rubrik Penilaian (Tugas 12)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Aplikasi berhasil di-deploy & aktif | 40% | Link diakses dosen/asisten dan benar-benar berfungsi saat penilaian |
| Analisis tanggung jawab PaaS vs IaaS | 30% | Perbandingan konkret, bukan definisi umum |
| Bukti proses deploy | 15% | Screenshot dashboard platform, log build |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI langkah umum deploy ke platform PaaS untuk orientasi awal; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py` atau menuliskan analisis akhir tanggung jawab PaaS vs IaaS. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- Karena hasil akhirnya adalah link publik yang bisa dicek langsung, dosen/asisten akan mengakses aplikasi kalian **secara langsung saat penilaian** — pastikan tetap aktif (tidak di-sleep karena tidak dipakai lama, atau kalian tahu cara membangunkannya) sampai jadwal penilaian selesai.
- `JURNAL.md` wajib mencatat langkah konfigurasi apa saja yang dilakukan di dashboard platform (bukan cuma "klik deploy") beserta screenshot tiap langkah penting di `bukti/`.
