"""
Tugas 15 - Simulasi Sensor Smart City

Beberapa "sensor" (thread berbeda) mengirim data periodik ke RabbitMQ.
Lengkapi TODO. Pastikan `docker compose up -d` sudah jalan.
"""

import json
import os
import random
import threading
import time

import pika

QUEUE_NAME = "data_sensor"
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")

SENSOR_LIST = [
    {"id": "sensor-lampu-01", "tipe": "lampu_jalan"},
    {"id": "sensor-udara-01", "tipe": "kualitas_udara"},
    {"id": "sensor-parkir-01", "tipe": "okupansi_parkir"},
]


def buat_channel(maks_percobaan: int = 10, jeda_detik: float = 2.0):
    """Buat koneksi & channel ke RabbitMQ dengan deklarasi durable queue."""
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
            print(
                f"Menunggu RabbitMQ siap di {RABBITMQ_HOST} "
                f"(percobaan {percobaan}/{maks_percobaan})..."
            )
            time.sleep(jeda_detik)


def baca_nilai_sensor(tipe: str) -> float:
    """Hasilkan nilai simulasi sesuai tipe sensor Smart City."""
    if tipe == "lampu_jalan":
        # 0 = mati, 1 = menyala
        return random.choice([0, 1])
    if tipe == "kualitas_udara":
        # Indeks Kualitas Udara (AQI) kisaran 20 - 200
        return round(random.uniform(20.0, 200.0), 2)
    if tipe == "okupansi_parkir":
        # Jumlah slot parkir terisi (0 - 50 slot)
        return random.randint(0, 50)
    return round(random.uniform(0.0, 100.0), 2)


def jalankan_sensor(sensor: dict):
    connection, channel = buat_channel()
    try:
        while True:
            pesan = {
                "sensor_id": sensor["id"],
                "tipe": sensor["tipe"],
                "nilai": baca_nilai_sensor(sensor["tipe"]),
                "timestamp": time.time(),
            }
            payload = json.dumps(pesan)
            channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=payload,
                properties=pika.BasicProperties(
                    delivery_mode=2,  # simpan pesan secara persisten di durable queue
                    content_type="application/json",
                ),
            )
            print(
                f"[{sensor['id']}] Data terkirim ke '{QUEUE_NAME}': "
                f"tipe={pesan['tipe']}, nilai={pesan['nilai']}"
            )
            time.sleep(random.uniform(2, 5))
    finally:
        if connection.is_open:
            connection.close()


def main():
    threads = []
    for sensor in SENSOR_LIST:
        t = threading.Thread(target=jalankan_sensor, args=(sensor,), daemon=True)
        threads.append(t)
        t.start()

    print(
        f"{len(SENSOR_LIST)} sensor berjalan, mengirim data ke queue '{QUEUE_NAME}'. "
        "Tekan Ctrl+C untuk berhenti."
    )
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nSimulasi sensor dihentikan.")


if __name__ == "__main__":
    main()
