from collections import deque
from typing import Dict, Optional, Tuple

import cv2
import numpy as np

from src import config

class TargetDetector:
    def __init__(
        self,
        min_contour_area: int = config.MIN_CONTOUR_AREA,
        smoothing_window: int = config.SMOOTHING_WINDOW,
        kernel_size: Tuple[int, int] = config.MORPH_KERNEL_SIZE,
    ) -> None:
        self.min_contour_area = min_contour_area
        self.kernel = np.ones(kernel_size, dtype=np.uint8)
        self._enemy_history: deque = deque(maxlen=smoothing_window)
        self._friendly_history: deque = deque(maxlen=smoothing_window)

    def clean_mask(self, mask: np.ndarray) -> np.ndarray:
        eroded = cv2.erode(mask, self.kernel, iterations=1)
        cleaned = cv2.dilate(eroded, self.kernel, iterations=2)
        return cleaned

    def _extract_largest_target(
        self,
        mask: np.ndarray,
        label: str,
        history: deque,
    ) -> Optional[Dict]:
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            history.clear()
            return None

        largest = max(contours, key=cv2.contourArea)
        area = float(cv2.contourArea(largest))
        if area < self.min_contour_area:
            history.clear()
            return None

        x, y, w, h = cv2.boundingRect(largest)
        moments = cv2.moments(largest)
        if moments["m00"] > 0:
            raw_cx = int(moments["m10"] / moments["m00"])
            raw_cy = int(moments["m01"] / moments["m00"])
        else:
            raw_cx = x + w // 2
            raw_cy = y + h // 2

        if history:
            prev_x, prev_y = history[-1]
            if abs(raw_cx - prev_x) > 120 or abs(raw_cy - prev_y) > 120:
                history.clear()

        history.append((raw_cx, raw_cy))
        smooth_cx = int(round(sum(pt[0] for pt in history) / len(history)))
        smooth_cy = int(round(sum(pt[1] for pt in history) / len(history)))

        return {
            "label": label,
            "center": (smooth_cx, smooth_cy),
            "raw_center": (raw_cx, raw_cy),
            "bbox": (int(x), int(y), int(w), int(h)),
            "area": area,
        }

    def detect(self, frame: np.ndarray) -> Tuple[Optional[Dict], Optional[Dict], Dict[str, np.ndarray]]:
        if frame is None or frame.size == 0:
            self._enemy_history.clear()
            self._friendly_history.clear()
            return None, None, {}

        blurred = cv2.GaussianBlur(frame, (5, 5), 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

        blue_raw = cv2.inRange(hsv, config.BLUE_LOWER, config.BLUE_UPPER)
        blue_mask = self.clean_mask(blue_raw)

        red_raw_1 = cv2.inRange(hsv, config.RED_LOWER_1, config.RED_UPPER_1)
        red_raw_2 = cv2.inRange(hsv, config.RED_LOWER_2, config.RED_UPPER_2)
        red_combined = cv2.bitwise_or(red_raw_1, red_raw_2)
        red_mask = self.clean_mask(red_combined)

        enemy = self._extract_largest_target(blue_mask, "ENEMY", self._enemy_history)
        friendly = self._extract_largest_target(red_mask, "FRIENDLY", self._friendly_history)

        return enemy, friendly, {"blue": blue_mask, "red": red_mask}

    def reset_history(self) -> None:
        self._enemy_history.clear()
        self._friendly_history.clear()
