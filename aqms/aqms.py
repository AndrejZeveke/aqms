from datetime import datetime

from config import (
    EMA_ALPHA, BUFFER_CAPACITY, DB_PATH, KEY_FILE,
    SIGNAL_PNG, RESTORED_PNG,
)
from src.sensor import fetch_pm25
from src.buffer import RingBuffer
from src.sampler import TimeSampler
from src.processing import EMA
from src.hardware_model import Quantizer
from src.visualize import plot_series
from src.db import Database
from src.crypto import Encryptor
from src.repository import MeasurementRepository, ArtifactRepository


def main():
    records = fetch_pm25()
    print(f"Received: {len(records)}")

    buf = RingBuffer(BUFFER_CAPACITY)
    for t, v in records:
        buf.push((t, v))

    sampler = TimeSampler(3600)
    sampled = []
    while len(buf):
        acc = sampler.accept(*buf.pop())
        if acc:
            sampled.append(acc)

    q = Quantizer(step=0.1, vmin=0.0, vmax=1000.0)
    quantized = [(t, q.quantize(v)) for t, v in sampled]

    ema = EMA(alpha=EMA_ALPHA)
    processed = [(t, ema.update(v)) for t, v in quantized]

    times = [t for t, _ in processed]
    raw = [v for _, v in quantized]
    proc = [v for _, v in processed]
    plot_series(times, raw, proc, SIGNAL_PNG)
    print(f"Saved: {SIGNAL_PNG}")

    db = Database(DB_PATH)
    enc = Encryptor(KEY_FILE)

    now = datetime.now().isoformat()
    db.execute(
        "INSERT OR IGNORE INTO users (id, username, email, created, active) "
        "VALUES (1, 'demo', 'demo@example.com', ?, 1)", (now,))
    db.execute(
        "INSERT OR IGNORE INTO addresses "
        "(id, line_1, city, country, latitude, longitude) "
        "VALUES (1, 'Moscow', 'Moscow', 'RU', 55.7558, 37.6173)")
    db.execute(
        "INSERT OR IGNORE INTO platforms (id, name, created, owner_id, address_id) "
        "VALUES (1, 'AQMS-demo', ?, 1, 1)", (now,))
    db.execute(
        "INSERT OR IGNORE INTO sensors (id, name, uuid, created, platform_id) "
        "VALUES (1, 'PM2.5-sensor', '00000000-0000-0000-0000-000000000001', ?, 1)",
        (now,))

    repo = MeasurementRepository(db, enc)
    for t, v in processed:
        repo.save(sensor_id=1, value=v, ts_iso=t)

    restored = repo.load_all(sensor_id=1)
    print(f"Stored & restored: {len(restored)} numeric records")

    assert len(restored) == len(processed), \
        f"length mismatch: {len(restored)} != {len(processed)}"
    mismatches = [
        (i, processed[i][1], restored[i]["value"])
        for i in range(len(processed))
        if processed[i][1] != restored[i]["value"]
    ]
    assert not mismatches, f"value mismatches: {mismatches[:5]}"
    print("Round-trip OK (numbers): values match")

    art = ArtifactRepository(db, enc)
    info = art.save_file("signal.png", SIGNAL_PNG, mime="image/png")
    print(f"Stored artifact: {info['name']} ({info['size']} bytes, "
          f"sha256={info['sha256'][:12]}...)")

    res = art.load_file("signal.png", RESTORED_PNG)
    print(f"Restored artifact: {res['path']} ({res['size']} bytes)")

    assert res["size"] == info["size"], "artifact size mismatch"
    assert res["sha256"] == info["sha256"], "artifact sha256 mismatch"
    print("Round-trip OK (artifact): PNG restored byte-for-byte identical")

    with open(RESTORED_PNG, "rb") as f:
        head = f.read(8)
    assert head == b"\x89PNG\r\n\x1a\n", "restored file is not a valid PNG"
    print("PNG signature OK")

    db.close()


if __name__ == "__main__":
    main()