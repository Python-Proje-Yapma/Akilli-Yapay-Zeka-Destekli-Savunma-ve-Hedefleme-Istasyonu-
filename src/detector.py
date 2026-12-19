from collections import deque
import cv2
import numpy as np
from src import config


class TargetDetector:
    """Mavi (Düşman) ve Kırmızı (Dost) hedefleri HSV, morfoloji ve yumuşatma ile tespit eder."""

    def __init__(self):
        self.kernel = np.ones(config.MORPH_KERNEL_SIZE, np.uint8)
        window = getattr(config, "SMOOTHING_WINDOW", 5)
        self.enemy_history = deque(maxlen=window)
        self.friendly_history = deque(maxlen=window)

    def get_blue_mask(self, hsv_frame):
        """Mavi unsurları (Düşman/FPV Dron) filtreler."""
        return cv2.inRange(hsv_frame, config.BLUE_LOWER, config.BLUE_UPPER)

    def get_red_mask(self, hsv_frame):
        """Kırmızı unsurları (Dost) çift HSV aralığı ile filtreler."""
        mask1 = cv2.inRange(hsv_frame, config.RED_LOWER_1, config.RED_UPPER_1)
        mask2 = cv2.inRange(hsv_frame, config.RED_LOWER_2, config.RED_UPPER_2)
        return cv2.bitwise_or(mask1, mask2)

    def clean_mask(self, mask):
        """Morfolojik işlemlerle (erode + dilate) kamera gürültüsünü temizler."""
        mask = cv2.erode(mask, self.kernel, iterations=2)
        mask = cv2.dilate(mask, self.kernel, iterations=2)
        return mask

    def _smooth_center(self, history, center):
        """Hareketli ortalama (Moving Average) ile hedef titremesini azaltır."""
        if center is None:
            history.clear()
            return None
        history.append(center)
        avg_x = int(sum(pt[0] for pt in history) / len(history))
        avg_y = int(sum(pt[1] for pt in history) / len(history))
        return (avg_x, avg_y)

    def find_largest_target(self, mask, history):
        """Maske içindeki en büyük geçerli konturun kutu, yumuşatılmış merkez ve alanını döndürür."""
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            history.clear()
            return None

        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)
        if area < config.MIN_CONTOUR_AREA:
            history.clear()
            return None

        x, y, w, h = cv2.boundingRect(largest)
        raw_center = (x + w // 2, y + h // 2)
        smooth_center = self._smooth_center(history, raw_center)

        return {
            "bbox": (x, y, w, h),
            "center": smooth_center,
            "area": float(area),
        }

    def detect(self, frame):
        """Ham BGR karesinden (enemy, friendly) hedef sözlüklerini döndürür."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        blue_mask = self.clean_mask(self.get_blue_mask(hsv))
        red_mask = self.clean_mask(self.get_red_mask(hsv))

        enemy = self.find_largest_target(blue_mask, self.enemy_history)
        friendly = self.find_largest_target(red_mask, self.friendly_history)

        return enemy, friendly