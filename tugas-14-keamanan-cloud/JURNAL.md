# Jurnal Proses — Tugas 14

## Hasil scan Gitleaks (Difa Auliya)
- **Pelaksana:** Difa Auliya (menggunakan **Gitleaks v8.30.1** lokal via `winget`).
- **Proses & kendala singkat:** Setelah instalasi, perintah `gitleaks` sempat tidak dikenali karena terminal VS Code masih mewarisi `PATH` lama (diatasi dengan memuat ulang `$env:Path`), lalu sempat muncul `Unknown report format` karena nama file report terpotong spasi saat *copy-paste* (`gitleaks-repo rt.json`). Setelah dijalankan ulang dengan perintah pendek (`gitleaks detect -s ..\.. -v -r gitleaks-report.json`), pemindaian berhasil memindai **102 commit** (~259,98 KB) dalam 757 ms.
- **Temuan (2 leaks) & tindak lanjut:**
  1. `tugas-13-saas-twelve-factor/app/bad_app.py` baris 16 (commit `5bdf092f`) — RuleID `stripe-access-token`, mendeteksi dummy key `sk_live_4f9a...2b3c`. Ini bahan latihan *before* Tugas 13 sehingga dipertahankan apa adanya dan solusinya sudah ada di `fixed_app.py`.
  2. `tugas-13-saas-twelve-factor/AUDIT-TEMPLATE.md` baris 32 (commit `c84e948b`) — RuleID `stripe-access-token`, mendeteksi kutipan utuh dummy key yang sama di laporan audit Tugas 13. Menjadi pelajaran penting agar tidak mengutip kredensial secara penuh di dokumentasi (harus disamarkan), dan untuk kredensial asli wajib segera **revoke & rotate**.
  3. Password dummy `SuperSecret123` pada `DATABASE_URL` di `bad_app.py` tidak tertangkap rule default Gitleaks, membuktikan scanner otomatis tetap perlu didampingi *code review* dan `.gitignore`.
- **Bukti tersimpan:** `bukti/gitleaks-report.json`, `bukti/gitleaks-scan.png`, dan `bukti/gitleaks-scan2.png`.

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

## Kendala setup GitHub Secrets/Actions
- ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
