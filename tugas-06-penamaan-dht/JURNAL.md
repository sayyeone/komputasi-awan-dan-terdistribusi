# Jurnal Proses — Tugas 6

## Implementasi find_successor
- Kesalahan pertama yang ditemui (mis. lupa wrap-around di ring):  tidak ditemukan kesalahan pada fungsi ini selama pengujian.
- Cara memperbaikinya: tidak diperlukan perbaikan. Wrap-around berhasil diuji ketika node 177 keluar dan tanggung jawab kurir dengan hash 175 beralih ke node 40.

## Skenario join/leave
- Hasil sebelum & sesudah node baru bergabung: Sebelum node baru bergabung, kurir-012 (hash=116) ditangani node 136. Setelah node-medan-1 (id=123) bergabung, kurir-012 berpindah ke node 123. Mapping kurir lain tidak berubah, misalnya kurir-001 tetap ditangani node 102 dan IP-nya tetap 192.168.1.10.
- Hasil sebelum & sesudah node keluar: Sebelum node-jakarta-1 (id=177) keluar, kurir-005 (hash=175) ditangani node 177. Setelah node keluar, kurir-005 berpindah ke node 40 (successor berikutnya, karena ring berputar kembali ke awal). Lookup kurir-001 dan kurir-002 tetap mengarah ke node dan IP yang sama.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 03/11/2026 | Gemini | Bertanya cara memvisualisasikan penempatan node, key hash, dan arah pencarian *successor* (`wrap-around`) pada struktur ring Chord DHT | AI menjelaskan konsep pengurutan ID searah jarum jam pada ruang hash melingkar serta bagaimana key jatuh ke node pertama dengan ID lebih besar atau kembali ke node terkecil | Menggambar dan menyusun sendiri diagram ring Chord menyesuaikan ID node dan hash kurir dari hasil simulasi kelompok (termasuk perpindahan key saat node 123 join dan node 177 keluar) |
