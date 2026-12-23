from typing import Dict, Optional, Tuple

from src import config

class Tracker:
    def __init__(
        self,
        frame_width: int = config.FRAME_WIDTH,
        frame_height: int = config.FRAME_HEIGHT,
        pan_min: int = config.PAN_MIN,
        pan_max: int = config.PAN_MAX,
        tilt_min: int = config.TILT_MIN,
        tilt_max: int = config.TILT_MAX,
        deadzone_px: int = config.TRACKER_DEADZONE_PX,
    ) -> None:
        self.frame_width = max(1, int(frame_width))
        self.frame_height = max(1, int(frame_height))
        self.pan_min = int(pan_min)
        self.pan_max = int(pan_max)
        self.tilt_min = int(tilt_min)
        self.tilt_max = int(tilt_max)
        self.deadzone_px = max(0, int(deadzone_px))

        self.pan_angle: int = config.PAN_CENTER
        self.tilt_angle: int = config.TILT_CENTER
        self.last_center: Optional[Tuple[int, int]] = None

    @staticmethod
    def _clamp(value: float, low: int, high: int) -> int:
        return int(max(low, min(high, round(value))))

    def map_to_angles(self, cx: int, cy: int) -> Tuple[int, int]:
        norm_x = max(0.0, min(1.0, cx / float(self.frame_width)))
        norm_y = max(0.0, min(1.0, cy / float(self.frame_height)))

        pan = self.pan_min + norm_x * (self.pan_max - self.pan_min)
        tilt = self.tilt_max - norm_y * (self.tilt_max - self.tilt_min)
        return self._clamp(pan, self.pan_min, self.pan_max), self._clamp(tilt, self.tilt_min, self.tilt_max)

    def update(self, target: Optional[Dict]) -> Dict:
        center_x = self.frame_width // 2
        center_y = self.frame_height // 2

        if target is None or "center" not in target:
            self.reset()
            return {
                "pan": self.pan_angle,
                "tilt": self.tilt_angle,
                "offset": (0, 0),
                "locked": False,
            }

        cx, cy = target["center"]
        dx = int(cx - center_x)
        dy = int(cy - center_y)

        if self.last_center is not None:
            prev_cx, prev_cy = self.last_center
            if abs(cx - prev_cx) <= self.deadzone_px and abs(cy - prev_cy) <= self.deadzone_px:
                return {
                    "pan": self.pan_angle,
                    "tilt": self.tilt_angle,
                    "offset": (dx, dy),
                    "locked": True,
                }

        self.last_center = (int(cx), int(cy))
        self.pan_angle, self.tilt_angle = self.map_to_angles(cx, cy)

        return {
            "pan": self.pan_angle,
            "tilt": self.tilt_angle,
            "offset": (dx, dy),
            "locked": True,
        }

    def reset(self) -> Tuple[int, int]:
        self.pan_angle = config.PAN_CENTER
        self.tilt_angle = config.TILT_CENTER
        self.last_center = None
        return self.pan_angle, self.tilt_angle
