import cv2
from src import config


class TargetDetector:
    def get_blue_mask(self, hsv_frame):
        """Mavi unsurlari (Dusman/FPV Dron) filtreler."""
        return cv2.inRange(hsv_frame, config.BLUE_LOWER, config.BLUE_UPPER)

    def get_red_mask(self, hsv_frame):
        """Kirmizi unsurlari (Dost) cift HSV araligi ile filtreler."""
        mask1 = cv2.inRange(hsv_frame, config.RED_LOWER_1, config.RED_UPPER_1)
        mask2 = cv2.inRange(hsv_frame, config.RED_LOWER_2, config.RED_UPPER_2)
        return cv2.bitwise_or(mask1, mask2)