import time
from typing import List, Optional, Tuple

from src import config

class MockSerialController:
    def __init__(
        self,
        port: str = config.SERIAL_PORT,
        baudrate: int = config.SERIAL_BAUDRATE,
        min_interval: float = config.SERIAL_MIN_INTERVAL,
        pan_bounds: Tuple[int, int] = (config.PAN_MIN, config.PAN_MAX),
        tilt_bounds: Tuple[int, int] = (config.TILT_MIN, config.TILT_MAX),
        verbose: bool = False,
    ) -> None:
        self.port = port
        self.baudrate = int(baudrate)
        self.min_interval = float(min_interval)
        self.pan_min, self.pan_max = int(pan_bounds[0]), int(pan_bounds[1])
        self.tilt_min, self.tilt_max = int(tilt_bounds[0]), int(tilt_bounds[1])
        self.verbose = bool(verbose)

        self.is_connected = True
        self._last_state: Optional[Tuple[int, int, int]] = None
        self._last_send_time = 0.0
        self.last_packet: Optional[str] = None
        self.sent_packets: List[str] = []

    def clamp_angles(self, pan: float, tilt: float) -> Tuple[int, int]:
        clamped_pan = int(max(self.pan_min, min(self.pan_max, round(pan))))
        clamped_tilt = int(max(self.tilt_min, min(self.tilt_max, round(tilt))))
        return clamped_pan, clamped_tilt

    def format_packet(self, pan: float, tilt: float, laser_active: bool) -> str:
        c_pan, c_tilt = self.clamp_angles(pan, tilt)
        laser_flag = 1 if laser_active else 0
        return f"<PAN:{c_pan},TILT:{c_tilt},LASER:{laser_flag}>"

    def send_command(
        self,
        pan: float,
        tilt: float,
        laser_active: bool,
        force: bool = False,
    ) -> Optional[str]:
        if not self.is_connected:
            return None

        c_pan, c_tilt = self.clamp_angles(pan, tilt)
        laser_flag = 1 if laser_active else 0
        state = (c_pan, c_tilt, laser_flag)
        now = time.monotonic()

        if not force:
            if state == self._last_state:
                return None
            if self._last_send_time > 0.0 and (now - self._last_send_time) < self.min_interval:
                return None

        packet = f"<PAN:{c_pan},TILT:{c_tilt},LASER:{laser_flag}>"
        self._last_state = state
        self._last_send_time = now
        self.last_packet = packet
        self.sent_packets.append(packet)

        if self.verbose:
            print(f"[SERIAL {self.port}@{self.baudrate}] -> {packet}")

        return packet

    def reset_turret(self) -> Optional[str]:
        return self.send_command(
            config.PAN_CENTER,
            config.TILT_CENTER,
            laser_active=False,
            force=True,
        )

    def close(self) -> None:
        if self.is_connected:
            self.reset_turret()
            self.is_connected = False
