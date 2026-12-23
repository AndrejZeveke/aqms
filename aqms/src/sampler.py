from datetime import datetime

class TimeSampler:
    def __init__(self, interval_seconds=3600):
        self.interval = interval_seconds
        self._last = None

    def accept(self, ts_iso, value):
        ts = datetime.fromisoformat(ts_iso)
        if self._last is None or (ts - self._last).total_seconds() >= self.interval:
            self._last = ts
            return (ts, value)
        return None