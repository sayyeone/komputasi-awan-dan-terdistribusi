# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

# Nonaktifkan prompt interaktif saat apt-get install dan atur zona waktu
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Jakarta

# Install tools otomasi (cron, rsync, curl, serta utilitas kompresi & proses)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        cron \
        rsync \
        curl \
        ca-certificates \
        tzdata \
        gzip \
        tar \
        procps && \
    ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && \
    echo $TZ > /etc/timezone && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

# Salin script otomasi, bersihkan CRLF (jika di-build dari Windows), dan beri izin eksekusi
COPY provision.sh .
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# Jalankan provision.sh otomatis saat container pertama kali menyala
# (simulasi user-data script saat provisioning VM cloud)
ENTRYPOINT ["./provision.sh"]
