import json
import hashlib
from datetime import datetime, timezone


class MeasurementRepository:
    """Сохранение и чтение числового ряда (после EMA)."""

    def __init__(self, db, enc):
        self.db = db
        self.enc = enc

    def save(self, sensor_id, value, ts_iso=None):
        ts = ts_iso or datetime.now(timezone.utc).isoformat()
        payload = json.dumps({"value": value}).encode("utf-8")
        token = self.enc.encrypt(payload)
        self.db.execute(
            "INSERT OR IGNORE INTO measurements "
            "(sensor_id, value_enc, created) VALUES (?, ?, ?)",
            (sensor_id, token, ts),
        )
        return ts

    def load_all(self, sensor_id):
        rows = self.db.fetchall(
            "SELECT id, value_enc, created FROM measurements "
            "WHERE sensor_id = ? ORDER BY id",
            (sensor_id,),
        )
        out = []
        for r in rows:
            payload = self.enc.decrypt(r["value_enc"])
            out.append({
                "id": r["id"],
                "value": json.loads(payload)["value"],
                "created": r["created"],
            })
        return out


class ArtifactRepository:
    """Сохранение и чтение бинарных артефактов (signal.png)."""

    def __init__(self, db, enc):
        self.db = db
        self.enc = enc

    def save_file(self, name, path, mime="image/png"):
        with open(path, "rb") as f:
            raw = f.read()
        token = self.enc.encrypt(raw)
        digest = hashlib.sha256(raw).hexdigest()
        ts = datetime.now(timezone.utc).isoformat()
        self.db.execute(
            "INSERT OR REPLACE INTO artifacts "
            "(name, mime, size, sha256, data_enc, created) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (name, mime, len(raw), digest, token, ts),
        )
        return {
            "name": name,
            "size": len(raw),
            "sha256": digest,
            "created": ts,
        }

    def load_file(self, name, out_path):
        rows = self.db.fetchall(
            "SELECT mime, size, sha256, data_enc, created FROM artifacts WHERE name = ?",
            (name,),
        )
        if not rows:
            raise FileNotFoundError(name)
        r = rows[0]
        raw = self.enc.decrypt(r["data_enc"])
        with open(out_path, "wb") as f:
            f.write(raw)
        return {
            "path": out_path,
            "size": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "expected_sha256": r["sha256"],
            "mime": r["mime"],
            "created": r["created"],
        }