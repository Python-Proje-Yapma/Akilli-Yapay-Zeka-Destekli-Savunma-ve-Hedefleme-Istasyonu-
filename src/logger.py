import csv
import os
import time
from datetime import datetime
from typing import Optional, Tuple

from src import config

class EventLogger:
    CSV_HEADERS = [
        "timestamp",
        "status",
        "target_x",
        "target_y",
        "laser_active",
        "pan",
        "tilt",
    ]

    def __init__(
        self,
        log_file: str = config.LOG_FILE_PATH,
        interval_seconds: float = config.LOG_INTERVAL_SECONDS,
    ) -> None:
        self.log_file = log_file
        self.interval_seconds = float(interval_seconds)

        self._last_status: Optional[str] = None
        self._last_log_time = 0.0

        self._ensure_file_with_header()

    def _ensure_file_with_header(self) -> None:
        parent_dir = os.path.dirname(os.path.abspath(self.log_file))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        needs_header = (not os.path.exists(self.log_file)) or (os.path.getsize(self.log_file) == 0)
        if needs_header:
            with open(self.log_file, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self.CSV_HEADERS)

    def log_event(
        self,
        status: str,
        target_center: Optional[Tuple[int, int]],
        laser_active: bool,
        pan: int,
        tilt: int,
        force: bool = False,
    ) -> bool:
        now = time.monotonic()
        status_changed = status != self._last_status
        interval_elapsed = (self._last_log_time == 0.0) or ((now - self._last_log_time) >= self.interval_seconds)

        if not (force or status_changed or interval_elapsed):
            return False

        tx = target_center[0] if target_center is not None else -1
        ty = target_center[1] if target_center is not None else -1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        row = [
            timestamp,
            status,
            int(tx),
            int(ty),
            1 if laser_active else 0,
            int(pan),
            int(tilt),
        ]

        with open(self.log_file, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)

        self._last_status = status
        self._last_log_time = now
        return True
