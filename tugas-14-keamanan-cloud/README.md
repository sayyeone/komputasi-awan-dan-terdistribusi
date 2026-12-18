# Tugas 14 (Pekan 14) — Keamanan Cloud

**Materi terkait:** Shared Responsibility Model, Identity & Access Management (IAM).

## Studi Kasus

Terjadi kebocoran data karena *access key* cloud (kredensial API) **ter-commit ke repositori GitHub publik**. Ini salah satu insiden keamanan cloud paling umum — bot pemindai otomatis di internet menemukan kredensial semacam ini **dalam hitungan menit** setelah ter-push ke repo publik.

## Tugas Kelompok

### Bagian 1 — Scan Repositori Sendiri (Wajib, Gratis, Cukup Laptop)

Gunakan **[Gitleaks](https://github.com/gitleaks/gitleaks)** (tool open-source gratis, jalan sepenuhnya lokal, tidak mengirim data kalian ke server manapun) untuk memindai **seluruh riwayat commit** repo fork kalian, mencari kredensial yang mungkin pernah ter-commit (termasuk dari tugas-tugas sebelumnya).

Instalasi (pilih sesuai OS, semua gratis):
```bash
# Mac (Homebrew)
brew install gitleaks

# Linux/Windows: download binary dari https://github.com/gitleaks/gitleaks/releases
```

Jalankan dari root repo kalian:
```bash
gitleaks detect --source . --verbose --report-path tugas-14-keamanan-cloud/bukti/gitleaks-report.json
```

- Jika ditemukan kredensial (termasuk yang sengaja dibuat contoh di Tugas 13 `bad_app.py` — itu memang ditaruh di sana **sebagai bahan latihan**, bukan kredensial asli), dokumentasikan temuannya.
- Simpan laporan (`gitleaks-report.json`) di folder `bukti/`.

### Bagian 2 — Praktik GitHub Secrets

1. Buat **GitHub Secret** di repo fork kalian (Settings → Secrets and variables → Actions), misalnya secret bernama `DUMMY_API_KEY` berisi nilai contoh (bukan kredensial asli).
2. Lengkapi `# TODO` di [`../.github/workflows/tugas-14-ci-example.yml`](../.github/workflows/tugas-14-ci-example.yml) — workflow GitHub Actions sederhana yang **memakai** secret tersebut sebagai environment variable saat berjalan, TANPA pernah menampilkan nilainya di log. **Catatan penting:** GitHub Actions hanya mengenali workflow yang berada di `.github/workflows/` pada **root repositori**, bukan di dalam folder tugas — karena itu file workflow-nya ditaruh di root, cukup dibatasi (`paths:`) agar hanya terpicu saat folder `tugas-14-keamanan-cloud/` berubah.
3. Jalankan workflow (push ke repo, atau trigger manual di tab Actions), tunjukkan di log bahwa secret tidak pernah tercetak dalam bentuk plain text (GitHub otomatis mask nilai secret di log — buktikan ini).
4. Screenshot halaman Settings → Secrets (tanpa membuka nilai secret-nya, cukup nama secretnya) dan log run workflow, simpan di `bukti/`.

### Bagian 3 — Analisis Shared Responsibility Model

Tulis di `README.md`:
1. Dalam kebocoran *access key* di skenario ini, bagian mana yang jadi **tanggung jawab penyedia cloud** dan bagian mana yang jadi **tanggung jawab pengguna** (developer)? Gunakan kerangka *Shared Responsibility Model*.
2. Kaitkan dengan `.gitignore` — jelaskan kenapa file `.env` (berisi config asli, ingat Tugas 13) **tidak boleh** ikut ter-commit, dan bagaimana `.gitignore` mencegah ini (lihat contoh di `.gitignore` folder ini).
3. Jelaskan konsep **least privilege** dalam IAM — kenapa access key sebaiknya dibatasi izinnya (mis. hanya bisa baca, tidak bisa hapus) dibanding memberi akses penuh (admin/root) ke semua service.

## Struktur Submission

```
tugas-14-keamanan-cloud/
├── README.md                          # Analisis Shared Responsibility Model + Least Privilege
├── JURNAL.md
├── .gitignore                          # Sudah disediakan sebagai contoh
├── .env.example                        # Template config (nilai asli TIDAK PERNAH di-commit)
└── bukti/
    ├── gitleaks-report.json
    └── (screenshot GitHub Secrets settings, log workflow run)

# Catatan: file workflow-nya ada di root repo, BUKAN di folder ini:
# .github/workflows/tugas-14-ci-example.yml   # Lengkapi TODO di sini
```

## Hasil Pemindaian Repositori dengan Gitleaks (Difa Auliya)

Pemindaian seluruh riwayat commit repositori dilakukan secara lokal menggunakan **Gitleaks v8.30.1** dari root repositori dengan perintah:

```powershell
gitleaks detect -s ..\.. -v -r gitleaks-report.json
```

**Ringkasan eksekusi:** `102 commits scanned`, total `~259,98 KB` dalam `757 ms`, ditemukan **2 temuan (`leaks found: 2`)**. Laporan lengkap tersimpan di [`bukti/gitleaks-report.json`](bukti/gitleaks-report.json) beserta tangkapan layar terminal di [`bukti/gitleaks-scan.png`](bukti/gitleaks-scan.png) dan [`bukti/gitleaks-scan2.png`](bukti/gitleaks-scan2.png).

| No | File & Baris | Commit | RuleID & Entropy | Secret Terdeteksi (Disamarkan) | Analisis & Tindak Lanjut |
|---|---|---|---|---|---|
| 1 | `tugas-13-saas-twelve-factor/app/bad_app.py` (baris 16) | `5bdf092f` (16 Jul 2026) | `stripe-access-token` (`4.33`) | `sk_live_4f9a...2b3c` | **Dummy latihan** yang sengaja ditanam sebagai bukti *before* Tugas 13 (tidak diubah; perbaikannya sudah dibuat di `fixed_app.py` menggunakan environment variable). |
| 2 | `tugas-13-saas-twelve-factor/AUDIT-TEMPLATE.md` (baris 32) | `c84e948b` (18 Des 2026) | `stripe-access-token` (`4.33`) | `sk_live_4f9a...2b3c` | **Kutipan dummy yang sama** dalam laporan audit Tugas 13. Membuktikan bahwa secret yang dikutip utuh di file dokumentasi Markdown tetap terdeteksi oleh pemindai otomatis. Dalam praktik nyata, dokumentasi harus menyamarkan secret (*redacted*), dan jika kredensial asli terlanjur ter-commit wajib segera dilakukan **revoke & rotate** serta pembersihan riwayat Git. |

**Catatan tambahan mengenai `DATABASE_URL` di `bad_app.py`:**
Kredensial dummy database (`postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders`) pada baris 14 `bad_app.py` tidak memicu rule bawaan Gitleaks karena pola dan entropinya berbeda dari format token penyedia tertentu seperti Stripe (`sk_live_...`). Hal ini menunjukkan bahwa *secret scanner* otomatis sangat membantu, tetapi **tidak boleh menjadi satu-satunya lapisan pertahanan** — tetap perlu dikombinasikan dengan *code review*, `.gitignore`, dan penyimpanan kredensial di environment variable / GitHub Secrets.

## Hasil Implementasi dan Pengujian GitHub Secrets (Glory Leontine & Adisty Fatika Ardani)

1. **Konfigurasi Repository Secret:**
   Secret contoh bernama `DUMMY_API_KEY` (berisi nilai dummy sepanjang 24 karakter) ditambahkan melalui menu **Settings → Secrets and variables → Actions** pada repositori GitHub. Nilai secret tidak pernah ditulis di kode sumber maupun di-commit ke repositori (di lokal hanya disediakan template `.env.example` dan aturan `.gitignore`). Bukti halaman konfigurasi tersimpan pada [`bukti/github secrets.png`](bukti/github%20secrets.png).
2. **Implementasi Workflow GitHub Actions:**
   Workflow [`.github/workflows/tugas-14-ci-example.yml`](../.github/workflows/tugas-14-ci-example.yml) ditempatkan di root repositori dengan pemicu manual (`workflow_dispatch`) dan otomatis (`push` pada `paths: tugas-14-keamanan-cloud/**`). Secret dipetakan ke environment variable `DUMMY_API_KEY: ${{ secrets.DUMMY_API_KEY }}` pada step `Pakai secret sebagai environment variable`, divalidasi keberadaannya, lalu digunakan dalam simulasi autentikasi tanpa mencetak nilainya secara langsung.
3. **Eksekusi Workflow & Pembuktian Auto-Masking (`***`):**
   Workflow dijalankan melalui tab **Actions** (Run `#10`, job `demo-secret-usage`) dan berhasil selesai dalam `4 detik` (`bukti/workflow log.png`). Log eksekusi menampilkan:
   - `Secret berhasil dimuat.`
   - `Panjang API key yang dipakai: 24 karakter`
   - Saat detail header eksekusi step dibuka pada baris 12–13 log ([`bukti/workflow-masking.png`](bukti/workflow-masking.png)), terbukti GitHub Actions secara otomatis menyamarkan nilai environment variable menjadi **`DUMMY_API_KEY: ***`**, sehingga nilai asli secret tidak pernah terekspos dalam bentuk *plain text* di log publik.

## Analisis Shared Responsibility Model (Yolanda)

Dalam skenario access key yang ter-commit ke repositori publik, pembagian tanggung jawabnya begini:

| Pihak | Tanggung jawab |
|---|---|
| Penyedia cloud | Keamanan *dari* cloud: pusat data, perangkat keras, hypervisor, dan layanan IAM itu sendiri tetap berfungsi. |
| Pengguna (developer) | Keamanan *di dalam* cloud: membuat, menyimpan, memakai, dan memutar (rotate) kredensial, serta mengatur izin akses. |

Kunci yang ter-commit adalah kelalaian pengguna, bukan kegagalan infrastruktur penyedia. Penyedia cloud biasanya membantu dengan peringatan atau pembatasan otomatis jika kunci bocor, tetapi itu bantuan tambahan dan bukan jaminan.

## Fungsi `.gitignore` untuk `.env`

File `.env` berisi konfigurasi asli (password database, API key). `.gitignore` memberi tahu Git agar mengabaikan file yang cocok dengan polanya, sehingga `.env` tidak ikut ter-commit saat `git add .`. Yang di-commit adalah `.env.example`, berisi nama variabel dengan nilai contoh, supaya anggota lain tahu variabel apa yang harus diisi.

Keterbatasannya: `.gitignore` hanya berlaku untuk file yang belum dilacak Git. Jika `.env` sudah pernah ter-commit, nilainya tetap ada di riwayat. Dalam kasus itu kunci harus dicabut dan diganti (revoke dan rotate), bukan hanya dihapus dari kode.

## Least Privilege pada IAM

Least privilege berarti sebuah identitas hanya diberi izin minimum yang dibutuhkan, pada sumber daya yang dibutuhkan saja. Contohnya, kunci yang hanya bisa membaca satu bucket, bukan kunci admin untuk semua layanan.

Manfaatnya terlihat saat kunci bocor: kerusakannya terbatas pada izin yang dimiliki kunci itu. Kunci baca-saja tidak bisa menghapus data, sedangkan kunci root bisa mengambil alih seluruh akun. Contoh dari proyek ini: processor di Tugas 15 memakai akun `minioadmin` (akses penuh) hanya untuk menulis ke satu bucket. Di produksi, sebaiknya dibuat pengguna khusus dengan izin tulis ke `smart-city-data` saja.

## Auto-masking GitHub Actions dan keterbatasannya

GitHub mengganti nilai secret yang tercetak di log dengan `***`. Mekanisme ini bergantung pada pencocokan nilai yang persis sama dengan secret terdaftar, sehingga punya batas:

- Nilai yang diubah bentuknya (di-encode, dipotong, dibalik, atau dipecah) bisa lolos dari masking.
- Nilai yang dihasilkan saat workflow berjalan tidak otomatis dianggap secret, kecuali didaftarkan lebih dulu.
- Masking hanya berlaku untuk log, tidak untuk file yang ditulis workflow atau data yang dikirim ke luar.
- Orang yang bisa mengubah workflow dapat membuatnya membocorkan secret, jadi akses tulis ke repositori perlu dibatasi.

Karena itu masking adalah lapisan pengaman terakhir. Pertahanan utamanya tetap tidak menulis secret di kode, memakai GitHub Secrets, dan membatasi izin.

## Rubrik Penilaian (Tugas 14)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Hasil scan Gitleaks & dokumentasinya | 25% | Laporan lengkap, temuan (jika ada) dijelaskan |
| Implementasi GitHub Secrets & workflow | 30% | Secret dipakai benar, tidak pernah tercetak plain text di log |
| Analisis Shared Responsibility Model | 30% | Pemetaan tanggung jawab spesifik ke skenario kebocoran, bukan definisi umum |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI gambaran umum Shared Responsibility Model/IAM untuk brainstorming; **tidak boleh** meminta AI menuliskan isi `# TODO` di workflow atau analisis akhir. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `README.md` wajib menjelaskan mengapa GitHub bisa otomatis mem-mask nilai secret di log Actions (apa mekanismenya, dan apa keterbatasannya — mis. tetap bisa bocor jika secret di-decode/encode ulang dalam log).
