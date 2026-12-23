import cv2
import numpy as np

from src import config

def _noop(_value: int) -> None:
    pass


def run_calibrator(camera_source=None) -> None:
    source = config.get_camera_source() if camera_source is None else camera_source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"[HATA] Kamera kaynağı açılamadı: {source}")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    controls_win = "HSV Kalibrasyon Kontrolleri"
    preview_win = "HSV Kalibrasyon - Maske & Sonuc"
    cv2.namedWindow(controls_win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(controls_win, 420, 320)

    cv2.createTrackbar("H Min", controls_win, int(config.BLUE_LOWER[0]), 179, _noop)
    cv2.createTrackbar("H Max", controls_win, int(config.BLUE_UPPER[0]), 179, _noop)
    cv2.createTrackbar("S Min", controls_win, int(config.BLUE_LOWER[1]), 255, _noop)
    cv2.createTrackbar("S Max", controls_win, int(config.BLUE_UPPER[1]), 255, _noop)
    cv2.createTrackbar("V Min", controls_win, int(config.BLUE_LOWER[2]), 255, _noop)
    cv2.createTrackbar("V Max", controls_win, int(config.BLUE_UPPER[2]), 255, _noop)

    kernel = np.ones(config.MORPH_KERNEL_SIZE, dtype=np.uint8)
    print("[KALIBRATOR] Başlatıldı. [P]: Değerleri yazdır | [R]: Sıfırla | [Q]: Çıkış")

    try:
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                print("[UYARI] Kameradan kare okunamadı, çıkılıyor...")
                break

            frame = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
            hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (5, 5), 0), cv2.COLOR_BGR2HSV)

            h_min = cv2.getTrackbarPos("H Min", controls_win)
            h_max = cv2.getTrackbarPos("H Max", controls_win)
            s_min = cv2.getTrackbarPos("S Min", controls_win)
            s_max = cv2.getTrackbarPos("S Max", controls_win)
            v_min = cv2.getTrackbarPos("V Min", controls_win)
            v_max = cv2.getTrackbarPos("V Max", controls_win)

            lower = np.array([min(h_min, h_max), min(s_min, s_max), min(v_min, v_max)], dtype=np.uint8)
            upper = np.array([max(h_min, h_max), max(s_min, s_max), max(v_min, v_max)], dtype=np.uint8)

            mask = cv2.inRange(hsv, lower, upper)
            mask = cv2.dilate(cv2.erode(mask, kernel, iterations=1), kernel, iterations=2)
            filtered = cv2.bitwise_and(frame, frame, mask=mask)

            mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            cv2.putText(
                mask_bgr,
                "TEMIZLENMIS MASKE",
                (12, 28),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )
            cv2.putText(
                filtered,
                "FILTRELENMIS GORUNTU  [P: Yazdir | Q: Cikis]",
                (12, 28),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 120),
                2,
            )

            combined = np.hstack((mask_bgr, filtered))
            cv2.imshow(preview_win, combined)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("p"), ord("P")):
                print("\n--- src/config.py için kopyalanabilir HSV değerleri ---")
                print(f"LOWER = np.array({lower.tolist()}, dtype=np.uint8)")
                print(f"UPPER = np.array({upper.tolist()}, dtype=np.uint8)")
                print("------------------------------------------------------\n")
            elif key in (ord("r"), ord("R")):
                cv2.setTrackbarPos("H Min", controls_win, int(config.BLUE_LOWER[0]))
                cv2.setTrackbarPos("H Max", controls_win, int(config.BLUE_UPPER[0]))
                cv2.setTrackbarPos("S Min", controls_win, int(config.BLUE_LOWER[1]))
                cv2.setTrackbarPos("S Max", controls_win, int(config.BLUE_UPPER[1]))
                cv2.setTrackbarPos("V Min", controls_win, int(config.BLUE_LOWER[2]))
                cv2.setTrackbarPos("V Max", controls_win, int(config.BLUE_UPPER[2]))
            elif key in (ord("q"), ord("Q")):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    run_calibrator()
