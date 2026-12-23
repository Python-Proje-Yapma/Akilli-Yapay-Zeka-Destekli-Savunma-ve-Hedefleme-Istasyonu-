import os
import numpy as np

FRAME_WIDTH = 640
FRAME_HEIGHT = 480

CAMERA_INDEX = 0

MAX_CONSECUTIVE_READ_FAILURES = 30

def get_camera_source() -> int:
    return CAMERA_INDEX

BLUE_LOWER = np.array([100, 120, 70], dtype=np.uint8)
BLUE_UPPER = np.array([135, 255, 255], dtype=np.uint8)

RED_LOWER_1 = np.array([0, 120, 70], dtype=np.uint8)
RED_UPPER_1 = np.array([10, 255, 255], dtype=np.uint8)

RED_LOWER_2 = np.array([170, 120, 70], dtype=np.uint8)
RED_UPPER_2 = np.array([180, 255, 255], dtype=np.uint8)

MORPH_KERNEL_SIZE = (5, 5)
MIN_CONTOUR_AREA = 800
SMOOTHING_WINDOW = 5

SERIAL_PORT = "COM3"
SERIAL_BAUDRATE = 115200
SERIAL_MIN_INTERVAL = 0.05

PAN_MIN = 0
PAN_MAX = 180
PAN_CENTER = 90

TILT_MIN = 0
TILT_MAX = 180
TILT_CENTER = 90

TRACKER_DEADZONE_PX = 6

FRIENDLY_WARNING_TEXT = "Burası askeri alandır, derhal uzaklaşın!"
AUDIO_COOLDOWN_SECONDS = 4.0
AUDIO_RATE = 155

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE_PATH = os.path.join(LOG_DIR, "defense_log.csv")
LOG_INTERVAL_SECONDS = 1.0

SNAPSHOT_DIR = os.path.join(BASE_DIR, "snapshots")

WINDOW_NAME = "Akilli Savunma Istasyonu - Taktik HUD"
DEBUG_BLUE_WINDOW = "Debug - Mavi Maske (Dusman)"
DEBUG_RED_WINDOW = "Debug - Kirmizi Maske (Dost)"

COLOR_ENEMY = (0, 0, 255)
COLOR_ENEMY_DARK = (0, 0, 140)
COLOR_FRIENDLY = (0, 220, 255)
COLOR_SCANNING = (0, 220, 120)
COLOR_HUD_BG = (18, 22, 28)
COLOR_TEXT_LIGHT = (240, 244, 248)
COLOR_TEXT_MUTED = (175, 185, 195)
COLOR_CROSSHAIR = (180, 255, 180)
