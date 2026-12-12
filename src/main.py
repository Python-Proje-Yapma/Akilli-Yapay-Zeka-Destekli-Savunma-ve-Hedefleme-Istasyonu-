import cv2
from src import config

def main():
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    if not cap.isOpened():
        print("[HATA] Kamera açılamadı!")
        return

    print("[BİLGİ] Kamera başlatıldı. Çıkış için 'Q' tuşuna basın.")

    while True:
        ret, frame = cap.read()

        if not ret:
            print("[HATA] Kameradan görüntü alınamıyor.")
            break

        cv2.imshow("Savunma Istasyonu - Ham Goruntu", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()