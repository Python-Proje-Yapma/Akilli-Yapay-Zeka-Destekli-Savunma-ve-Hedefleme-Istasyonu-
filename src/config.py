import numpy as np
# Kamera Ayarları
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
# HSV Renk Aralıkları (Mavi - Düşman / FPV Dron)
BLUE_LOWER = np.array([100, 150, 70])
BLUE_UPPER = np.array([140, 255, 255])
# HSV Renk Aralıkları (Kırmızı - Dost Unsur, çift aralık)
RED_LOWER_1 = np.array([0, 120, 70])
RED_UPPER_1 = np.array([10, 255, 255])
RED_LOWER_2 = np.array([170, 120, 70])
RED_UPPER_2 = np.array([180, 255, 255])
# Görüntü İşleme Sabitleri
MORPH_KERNEL_SIZE = (5, 5)
MIN_CONTOUR_AREA = 800
SMOOTHING_WINDOW = 5