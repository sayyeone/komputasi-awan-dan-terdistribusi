"""
Tugas 15 - Processor: konsumsi data sensor dari RabbitMQ, simpan ke MinIO
sebagai object JSON (simulasi menyimpan data ke "cloud storage").
"""

import io
import json
import os
import time
from datetime import datetime

import pika
from minio import Minio

QUEUE_NAME = "data_sensor"
BUCKET_NAME = "smart-city-data"

# Konfigurasi dibaca dari environment variable (prinsip Twelve-Factor, Tugas 13);
# nilai bawaan sesuai docker-compose.yml untuk uji lokal.
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
MINIO_ENDPOINT = os.environ.get("MINIO_ENDPOINT", "localhost:9000")

minio_client = Minio(
    MINIO_ENDPOINT,
    access_key=os.environ.get("MINIO_ACCESS_KEY", "minioadmin"),
    secret_key=os.environ.get("MINIO_SECRET_KEY", "minioadmin"),
    secure=False,
)


def pastikan_bucket_ada(maks_percobaan: int = 10, jeda_detik: float = 2.0):
    # TODO 1: cek apakah BUCKET_NAME sudah ada, jika belum, buat.
    # Diulang beberapa kali karena MinIO butuh waktu untuk siap setelah docker compose up.
    for percobaan in range(1, maks_percobaan + 1):
        try:
            if not minio_client.bucket_exists(BUCKET_NAME):
                minio_client.make_bucket(BUCKET_NAME)
                print(f"Bucket '{BUCKET_NAME}' dibuat.")
            return
        except Exception as err:
            if percobaan == maks_percobaan:
                raise
            print(f"Menunggu MinIO siap ({percobaan}/{maks_percobaan}): {err}")
            time.sleep(jeda_detik)


def simpan_ke_minio(pesan: dict):
    """Simpan satu data sensor sebagai object JSON terpisah di MinIO."""
    nama_object = f"{pesan['sensor_id']}/{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.json"
    data_bytes = json.dumps(pesan).encode()

    # TODO 2: upload data_bytes ke MinIO.
    minio_client.put_object(
        bucket_name=BUCKET_NAME,
        object_name=nama_object,
        data=io.BytesIO(data_bytes),
        length=len(data_bytes),
        content_type="application/json",
    )
    print(f"Tersimpan ke MinIO: {BUCKET_NAME}/{nama_object}")


def callback(ch, method, properties, body):
    try:
        pesan = json.loads(body)
        print(f"Menerima data dari {pesan['sensor_id']}: {pesan['nilai']:.2f}")
        simpan_ke_minio(pesan)
    except (json.JSONDecodeError, KeyError) as err:
        # Pesan rusak tidak akan pernah berhasil diproses, jadi dibuang
        print(f"Pesan tidak valid, dibuang: {err}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return
    except Exception as err:
        # Penyimpanan gagal: kembalikan ke queue supaya data tidak hilang
        print(f"Gagal menyimpan ke MinIO, pesan dikembalikan ke queue: {err}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
        time.sleep(2)
        return

    # TODO 3: acknowledgement HANYA setelah berhasil disimpan. Jika processor
    # crash sebelum baris ini, RabbitMQ mengirim ulang pesannya.
    ch.basic_ack(delivery_tag=method.delivery_tag)


def buat_channel(maks_percobaan: int = 10, jeda_detik: float = 2.0):
    params = pika.ConnectionParameters(host=RABBITMQ_HOST, heartbeat=60)
    for percobaan in range(1, maks_percobaan + 1):
        try:
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            return connection, channel
        except pika.exceptions.AMQPConnectionError:
            if percobaan == maks_percobaan:
                raise
            print(f"Menunggu RabbitMQ siap ({percobaan}/{maks_percobaan})...")
            time.sleep(jeda_detik)


def main():
    pastikan_bucket_ada()

    # TODO 4: koneksi ke RabbitMQ, queue yang SAMA dengan publisher (durable=True),
    # daftarkan callback, lalu mulai mengonsumsi.
    connection, channel = buat_channel()
    channel.basic_qos(prefetch_count=1)  # satu pesan sekali waktu
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback, auto_ack=False)

    print(f"Menunggu data sensor dari queue '{QUEUE_NAME}'... (Ctrl+C untuk berhenti)")
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\nProcessor dihentikan.")
        channel.stop_consuming()
    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()
