#!/bin/bash
# provision.sh - simulasi user data script: backup terjadwal FoodGo
# Berhenti jika ada perintah gagal atau variabel belum diisi
set -euo pipefail

echo "[provision] Mulai..."

# 1. Siapkan folder data, folder backup, dan file log
mkdir -p /opt/foodgo/data /opt/foodgo/backup
touch /var/log/foodgo-backup.log

# 2. Buat data contoh yang akan di-backup
echo "order-001,nasi goreng,25000" > /opt/foodgo/data/orders.csv

# 3. Buat script backup
cat > /usr/local/bin/backup.sh <<'BACKUP'
#!/bin/bash
set -euo pipefail
# Nama folder backup memakai tanggal dan jam
TUJUAN="/opt/foodgo/backup/$(date +%Y%m%d-%H%M%S)"
# Salin seluruh isi folder data
rsync -a /opt/foodgo/data/ "$TUJUAN/"
# Catat ke log
echo "$(date '+%F %T') backup sukses: $TUJUAN" >> /var/log/foodgo-backup.log
# Simpan 5 backup terbaru, hapus yang lebih lama
ls -1d /opt/foodgo/backup/*/ | head -n -5 | xargs -r rm -rf
BACKUP
chmod +x /usr/local/bin/backup.sh

# 4. Jadwalkan backup tiap 1 menit
echo "* * * * * root /usr/local/bin/backup.sh >> /var/log/foodgo-backup.log 2>&1" > /etc/cron.d/foodgo-backup
chmod 644 /etc/cron.d/foodgo-backup

# 5. Jalankan backup pertama tanpa menunggu jadwal
/usr/local/bin/backup.sh

# 6. Nyalakan layanan cron
cron

echo "[provision] Selesai. Log: /var/log/foodgo-backup.log"

# 7. Lanjutkan ke perintah container, atau buka shell
if [ $# -gt 0 ]; then
    exec "$@"
fi
exec bash
