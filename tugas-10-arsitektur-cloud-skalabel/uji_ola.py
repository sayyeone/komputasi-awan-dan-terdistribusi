import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://localhost:8080/"
TOTAL, KONKUREN = 300, 30


def kirim(_):
    mulai = time.time()
    try:
        with urllib.request.urlopen(URL, timeout=5) as r:
            r.read()
        return True, (time.time() - mulai) * 1000
    except Exception:
        return False, 0


awal = time.time()
with ThreadPoolExecutor(KONKUREN) as pool:
    hasil = list(pool.map(kirim, range(TOTAL)))
durasi = time.time() - awal

latensi = sorted(ms for ok, ms in hasil if ok)
print(f"Sukses: {len(latensi)}, Gagal: {TOTAL - len(latensi)}")
print(f"Durasi total: {durasi:.2f} detik")
if latensi:
    print(f"Latensi rata-rata: {sum(latensi)/len(latensi):.1f} ms")
    print(f"Latensi p95: {latensi[int(len(latensi)*0.95)-1]:.1f} ms")
