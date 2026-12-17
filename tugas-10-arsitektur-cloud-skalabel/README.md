# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Implementasi Multi-Instance (Horizontal Scaling)

Untuk mensimulasikan arsitektur yang skalabel tanpa harus menyalin kode sumber secara berulang, sistem ini menerapkan konsep *stateless replicated services* menggunakan Docker Compose:

1. **Satu Image, Banyak Replika (`app/app.py`):**
   Seluruh service aplikasi (`app1`, `app2`, `app3`, dan `app4`) dibangun menggunakan kode sumber dan `Dockerfile` yang sama dari direktori `./app`. Setiap container menjalankan server HTTP berbasis `ThreadingHTTPServer` yang mendengarkan pada port internal `8000`.
2. **Identifikasi Instance melalui Environment Variable (`INSTANCE_ID`):**
   Karena setiap container memiliki kode yang identik, pembeda identitas antar-instance diatur secara dinamis melalui *environment variable* `INSTANCE_ID` di dalam `docker-compose.yml` (`INSTANCE_ID=app1`, `app2`, `app3`, `app4`). Nilai ini dibaca oleh `app/app.py` melalui `os.environ.get("INSTANCE_ID")` dan dikembalikan pada setiap *response* HTTP sehingga distribusi beban dari Load Balancer dapat diamati secara langsung.
3. **Pembatasan Resource per Instance:**
   Setiap container aplikasi dibatasi kapasitasnya menjadi `cpus: 0.5` dan `mem_limit: 256m` untuk merepresentasikan spesifikasi server kecil (*horizontal scale-out*) yang total kapasitasnya sebanding saat dibandingkan dengan skenario *vertical scaling* (1 instance besar dengan 2 CPU dan 1 GB RAM).
4. **Jaringan Internal & Service Discovery Docker Compose:**
   Docker Compose menempatkan seluruh container dalam satu *bridge network* internal sehingga `nginx` dapat meneruskan trafik langsung menggunakan nama service (`app1:8000` hingga `app4:8000`) melalui DNS internal Docker tanpa perlu mengatur IP statis.
5. **Simulasi Scale-Up Horizontal:**
   Penambahan kapasitas dari 3 instance menjadi 4 instance dilakukan dengan menambahkan service `app4` pada `docker-compose.yml` dan mendaftarkannya ke blok `upstream` di `nginx/nginx.conf`, lalu menjalankan ulang `docker compose up --build -d`.


## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Bukti Distribusi Beban

Hasil `load_test.py` (diuji Dipi), 300 request, concurrency 30:

| Skenario | app1 | app2 | app3 | app4 | Error |
|---|---|---|---|---|---|
| 3 instance | 100 | 100 | 100 | - | 0 |
| 4 instance | 75 | 75 | 75 | 75 | 0 |

Screenshot ada di folder `bukti/`.

### Uji Ketahanan Saat Satu Instance Mati (Failover)

Pengujian dilakukan oleh Adisty pada konfigurasi 4 instance (`app1`–`app4`) dengan 300 request dan `concurrency` 30. Saat `load_test.py` sedang berjalan, container `app2` dimatikan secara paksa (`docker compose kill app2` hingga berstatus `Exited (137)`).

| Skenario | app1 | app2 | app3 | app4 | Total Berhasil | Error | Durasi |
|---|---|---|---|---|---|---|---|
| 4 instance (`app2` mati di tengah uji) | 92 | 22 | 93 | 93 | 300 | 0 | 0,91 s |

Hasil pengamatan:
- `app2` hanya sempat melayani **22 request** sebelum container berhenti.
- Setelah `app2` mati, Nginx secara otomatis mengalihkan (*failover* melalui mekanisme `proxy_next_upstream`) sisa **278 request** secara merata ke instance yang masih aktif (`app1`: 92, `app3`: 93, `app4`: 93).
- Seluruh **300 request tetap berhasil (0 error)** tanpa memutus layanan ke client. Bukti pengujian tersimpan pada `bukti/uji-instance-mati.png`.

## Perbandingan Horizontal vs Vertical Scaling

| Skenario (rata-rata 3 percobaan) | Sukses | Gagal | Durasi | Latensi rata-rata | p95 |
|---|---|---|---|---|---|
| Vertical: 1 x (2 CPU, 1 GB) | 300 | 0 | 1,50 s | 98,5 ms | 218,6 ms |
| Horizontal: 4 x (0,5 CPU, 256 MB) | 300 | 0 | 0,99 s | 91,5 ms | 171,9 ms |

Horizontal menyelesaikan beban lebih cepat. Selisih latensi rata-ratanya kecil dan rentang antar percobaan tumpang tindih. Beban aplikasi hanya `sleep`, sehingga hasil ini belum mewakili beban berat di CPU.

Untuk kasus thundering herd seperti TicketGo, kami menilai horizontal lebih tangguh karena kapasitas bisa terus ditambah dan instance lain dapat tetap melayani jika satu mati. Vertical dibatasi ukuran satu mesin dan menjadi single point of failure. Hal ini terbukti pada uji failover di atas: saat `app2` mati mendadak di tengah beban, ketiga instance lain langsung mengambil alih sisa trafik dengan 0 error.

## Keterbatasan Simulasi

- Instance ditambah manual dengan mengubah file konfigurasi, dan tidak ada scale-down otomatis.
- Semua container berbagi satu laptop, dan Nginx sendiri masih menjadi single point of failure.
- Beban 300 request jauh lebih kecil dari skenario 1 juta pengguna.

Agar otomatis seperti AWS Auto Scaling Group, diperlukan pengumpul metrik (CPU, jumlah request), auto-scaler dengan aturan naik dan turun, health check untuk mengganti instance mati, dan pendaftaran instance baru ke load balancer secara otomatis.

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).
