# Jurnal Proses — Tugas 14

## Hasil scan Gitleaks (Difa Auliya)
- **Pelaksana:** Difa Auliya (menggunakan **Gitleaks v8.30.1** lokal via `winget`).
- **Proses & kendala singkat:** Setelah instalasi, perintah `gitleaks` sempat tidak dikenali karena terminal VS Code masih mewarisi `PATH` lama (diatasi dengan memuat ulang `$env:Path`), lalu sempat muncul `Unknown report format` karena nama file report terpotong spasi saat *copy-paste* (`gitleaks-repo rt.json`). Setelah dijalankan ulang dengan perintah pendek (`gitleaks detect -s ..\.. -v -r gitleaks-report.json`), pemindaian berhasil memindai **102 commit** (~259,98 KB) dalam 757 ms.
- **Temuan (2 leaks) & tindak lanjut:**
  1. `tugas-13-saas-twelve-factor/app/bad_app.py` baris 16 (commit `5bdf092f`) — RuleID `stripe-access-token`, mendeteksi dummy key `sk_live_4f9a...2b3c`. Ini bahan latihan *before* Tugas 13 sehingga dipertahankan apa adanya dan solusinya sudah ada di `fixed_app.py`.
  2. `tugas-13-saas-twelve-factor/AUDIT-TEMPLATE.md` baris 32 (commit `c84e948b`) — RuleID `stripe-access-token`, mendeteksi kutipan utuh dummy key yang sama di laporan audit Tugas 13. Menjadi pelajaran penting agar tidak mengutip kredensial secara penuh di dokumentasi (harus disamarkan), dan untuk kredensial asli wajib segera **revoke & rotate**.
  3. Password dummy `SuperSecret123` pada `DATABASE_URL` di `bad_app.py` tidak tertangkap rule default Gitleaks, membuktikan scanner otomatis tetap perlu didampingi *code review* dan `.gitignore`.
- **Bukti tersimpan:** `bukti/gitleaks-report.json`, `bukti/gitleaks-scan.png`, dan `bukti/gitleaks-scan2.png`.

## Kendala setup GitHub Secrets/Actions
- **(Glory Leontine):** Saat menambahkan secret `DUMMY_API_KEY` dan melengkapi workflow di `.github/workflows/tugas-14-ci-example.yml`, tidak ada kendala teknis yang berarti. Perhatian utamanya hanya memastikan penulisan nama secret di file workflow sama persis dengan di Settings → Secrets and variables → Actions, serta memastikan nilai secret tidak ikut tercetak di log atau ter-commit ke repositori.
- **(Adisty Fatika Ardani):**
  - **Lokasi workflow & trigger `paths`:** GitHub Actions hanya mengenali file workflow di `.github/workflows/tugas-14-ci-example.yml` pada root repositori, sedangkan aturan `push.paths` dibatasi hanya untuk perubahan di `tugas-14-keamanan-cloud/**`. Karena itu, pengujian dijalankan manual lewat tombol **Run workflow** (`workflow_dispatch`) di tab Actions.
  - **Verifikasi tampilan masking `***` di log Actions:** Pada tampilan ringkas log job `demo-secret-usage` (`bukti/workflow log.png`), hanya output `echo` (baris 14–17) yang langsung terlihat sehingga tanda sensor `***` belum tampak. Setelah memperluas baris grup `Run if [ -z "$DUMMY_API_KEY" ]; then` (baris 1–13) pada Run `#10` (`bukti/workflow-masking.png`), bagian `env:` menampilkan `DUMMY_API_KEY: ***` dan panjang nilai terbaca `24 karakter` tanpa menampilkan *plain text* secret.
  - **Peringatan runner (*Annotations*):** Muncul `1 warning` bawaan runner pada bagian *Annotations* halaman run workflow, namun tidak menghambat proses checkout maupun pembacaan secret sehingga job selesai sukses dalam 4 detik.

## Kontribusi Anggota

* **Difa Aulia:** memindai repositori dengan Gitleaks dan mendokumentasikan temuannya.
* **Glory Leontine:** membuat GitHub Secret `DUMMY_API_KEY` dan melengkapi workflow GitHub Actions.
* **Adisty Fatika Ardani:** menjalankan workflow, mengambil bukti masking `***` pada log Actions, mendokumentasikan hasil pengujian Secrets di `README.md`, serta mencatat kendala eksekusi di `JURNAL.md`.
* **Yolanda Elva:** menulis analisis Shared Responsibility Model, fungsi `.gitignore`, least privilege IAM, dan mekanisme auto-masking di `README.md`, serta mengintegrasikan `JURNAL.md`.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 18 Desember 2026 | Gemini | Menanyakan cara men-trigger workflow lewat `workflow_dispatch` serta bagian log GitHub Actions mana yang menampilkan pembuktian masking `***` pada environment variable | Menjelaskan langkah menjalankan `workflow_dispatch` di tab Actions serta cara membuka blok `env:` pada baris grup `Run` di log job tanpa perlu mencetak nilai secret langsung | Menjalankan sendiri workflow Run `#10` di GitHub Actions, memverifikasi `DUMMY_API_KEY: ***` pada log (`bukti/workflow-masking.png`), serta mendokumentasikan hasil dan kendalanya di `README.md` dan `JURNAL.md` |
