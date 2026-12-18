# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** Awan Wawan  
**Penyusun Laporan & Integrasi:** Difa Auliya *(berdasarkan audit awal oleh Yolanda Elva Angelica di `AUDIT-YOLANDA.md`, implementasi perbaikan oleh Adisty Fatika Ardani, dan pengujian oleh Glory Leonthine Angi')*

## Factor I — Codebase

**Temuan:**
Pada `app/bad_app.py` (baris 14, 15, 17, dan 23), konfigurasi khusus satu environment (`DATABASE_URL`, `PAYMENT_API_KEY`, `LOG_PATH`, dan URL payment gateway) tertanam langsung di dalam kode sumber. Akibatnya, satu codebase yang sama tidak dapat langsung di-deploy ke berbagai lingkungan (*development*, *staging*, *production*) tanpa mengedit kode sumber atau membuat salinan/cabang kode yang berbeda-beda antar environment.

**Perbaikan:**
Seluruh nilai spesifik environment dipisahkan keluar dari kode sumber pada `app/fixed_app.py` sehingga cukup ada **satu codebase** di repositori Git untuk semua deploy, sementara perbedaan environment cukup diatur lewat *environment variable*. File `app/bad_app.py` tetap dibiarkan utuh di version control sebagai bukti *before*, dan terverifikasi tidak berubah melalui `git diff app/bad_app.py` yang kosong (`bukti/git diff bad app.png`).

## Factor II — Dependencies

**Temuan:**
Pada baris 12 `app/bad_app.py`, kode mengimpor paket pihak ketiga (`import requests`), tetapi tidak ada file deklarasi dependency (`requirements.txt`) maupun penguncian versi. Aplikasi mengasumsikan `requests` sudah tersedia secara global di sistem, sehingga rawan gagal (`ModuleNotFoundError`) saat dipindah ke server bersih atau menghasilkan perilaku berbeda akibat perbedaan versi library.

**Perbaikan:**
Menambahkan file `app/requirements.txt` yang mendeklarasikan dependency secara eksplisit dengan versi terkunci:

```text
requests==2.32.3
```

Isolasi dependency diuji dengan membuat *virtual environment* bersih (`venv`) dan menginstal `app/requirements.txt`. Hasil `pip list` pada `bukti/isolasi venv.png` membuktikan hanya `requests 2.32.3` beserta dependensi transitifnya (`certifi`, `charset-normalizer`, `idna`, `urllib3`) yang terpasang.

## Factor III — Config

**Temuan 1 (Kredensial, Endpoint Hardcoded, dan Kebocoran Secret di Log):**
- Baris 14: `DATABASE_URL = "postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders"` menanam kredensial database langsung di kode.
- Baris 15: `PAYMENT_API_KEY = "sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c"` menanam *live API key* produksi di kode sumber.
- Baris 23: endpoint payment gateway (`https://api.paymentgateway.example.com/v1/notify`) ditulis langsung di dalam fungsi `kirim_notifikasi_pembayaran()`, sehingga tidak bisa diarahkan ke server sandbox/staging tanpa mengubah kode.
- Baris 36 (temuan tambahan): `print(f"Menghubungkan ke database: {DATABASE_URL}")` mencetak password database (`SuperSecret123`) secara terbuka ke terminal/log, seperti terbukti saat `bad_app.py` dijalankan pada `bukti/env var belum di set.png`.

**Perbaikan 1:**
- Seluruh konfigurasi wajib (`DATABASE_URL`, `PAYMENT_API_KEY`, `PAYMENT_GATEWAY_URL`) dipindahkan ke *environment variable* dan dibaca melalui fungsi `muat_konfigurasi()` di `app/fixed_app.py`.
- Ditambahkan validasi *fail-fast*: jika ada variabel wajib yang belum di-set, aplikasi langsung menampilkan pesan error yang jelas dan berhenti dengan `sys.exit(1)` (terbukti di `bukti/after tanpa env.png`).
- Ditambahkan fungsi `ringkas_target_database()` berbasis `urllib.parse.urlsplit` agar log hanya menampilkan skema, host, port, dan nama database (`postgresql://localhost:5432/orders`) tanpa membocorkan username/password (terbukti di `bukti/after dengan env.png`).
- Menambahkan `timeout=10` pada panggilan `requests.post(...)` serta mengambil URL dan API key dari dictionary `config`.

**Temuan 2 (Path Lokal Developer Hardcoded):**
- Baris 17: `LOG_PATH = "/Users/developer-a/foodgo/logs/app.log"` mengasumsikan struktur direktori lokal laptop satu developer (macOS). Saat `bad_app.py` dijalankan di mesin lain (Windows), aplikasi langsung crash dengan error `FileNotFoundError: [Errno 2] No such file or directory: '/Users/developer-a/foodgo/logs/app.log'` (terbukti pada `bukti/env var belum di set.png`).

**Perbaikan 2:**
- Menghapus `LOG_PATH` dan penulisan manual `open(LOG_PATH, "a")`.
- Mengalihkan seluruh pencatatan log ke `stdout` sebagai *event stream* melalui `logging.StreamHandler(sys.stdout)` dengan level log yang bisa dikonfigurasi lewat environment variable opsional `LOG_LEVEL` (default `INFO`), sehingga aplikasi berjalan portabel di Windows, Linux, maupun container tanpa bergantung pada path folder lokal.

## Mengapa Config di Environment Variable Lebih Baik daripada Hardcoded

Menyimpan konfigurasi di *environment variable* memisahkan **kode aplikasi** (yang sama di semua tempat) dari **konfigurasi lingkungan** (yang berbeda antara laptop developer, staging, dan produksi). Pendekatan ini jauh lebih aman dan portabel dibanding menuliskan konfigurasi secara hardcoded, karena rotasi password/API key dapat dilakukan tanpa mengubah atau mem-build ulang kode, serta mencegah data sensitif masuk ke riwayat Git.

**Skenario konkret kegagalan jika config tetap hardcoded:**
1. **Kebocoran kredensial di repository Git publik/bersama:** Karena `DATABASE_URL` (berisi `SuperSecret123`) dan `PAYMENT_API_KEY` (`sk_live_...`) berada di dalam kode, sekali ter-commit ke repositori publik GitHub, kredensial tersebut tersimpan permanen di commit history. Bot pemindai rahasia dapat langsung mengambil API key atau mengakses database produksi dalam hitungan menit.
2. **Aplikasi langsung crash saat dipindah ke server/OS lain:** Seperti yang terbukti pada pengujian `bad_app.py` (`bukti/env var belum di set.png`), path `/Users/developer-a/foodgo/logs/app.log` tidak ditemukan di sistem operasi lain sehingga aplikasi langsung gagal start dengan `FileNotFoundError`.
3. **Salah sasaran environment saat testing:** Karena URL payment gateway dan `sk_live_...` tertanam di kode, developer yang menguji fitur di laptop berisiko mengirim request ke gateway produksi sungguhan alih-alih server sandbox, yang dapat memicu transaksi atau notifikasi palsu ke pelanggan nyata.

## Ringkasan Perubahan di `fixed_app.py`

| Aspek | `app/bad_app.py` (Before) | `app/fixed_app.py` (After) | Bukti Pengujian |
|---|---|---|---|
| **Codebase (Factor I)** | Nilai spesifik environment tertanam di kode | Satu codebase bebas konfigurasi spesifik environment; `bad_app.py` tetap utuh | `bukti/git diff bad app.png` |
| **Dependencies (Factor II)** | `import requests` tanpa file dependency/versi | Dideklarasikan & dikunci di `app/requirements.txt` (`requests==2.32.3`) | `bukti/isolasi venv.png` |
| **Kredensial & Endpoint (Factor III)** | `DATABASE_URL`, `PAYMENT_API_KEY`, dan URL gateway hardcoded | Dibaca dari `os.environ` lewat `muat_konfigurasi()` dengan validasi variabel wajib & `timeout=10` | `bukti/after tanpa env.png`, `bukti/after dengan env.png` |
| **Keamanan Output Log** | `print(DATABASE_URL)` membocorkan password `SuperSecret123` | `ringkas_target_database()` hanya menampilkan `scheme://host:port/db` tanpa kredensial | `bukti/env var belum di set.png` vs `bukti/after dengan env.png` |
| **Logging & Path Lokal** | Menulis ke `LOG_PATH = "/Users/developer-a/..."` (crash `FileNotFoundError`) | Mengirim log ke `stdout` via `logging.StreamHandler(sys.stdout)` + `LOG_LEVEL` env var | `bukti/env var belum di set.png` vs `bukti/after dengan env.png` |
