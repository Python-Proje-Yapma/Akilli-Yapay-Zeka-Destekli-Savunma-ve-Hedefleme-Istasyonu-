import cv2
from src import config
from src.detector import TargetDetector
def main():
cap = cv2.VideoCapture(config.CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
if not cap.isOpened():
print("[HATA] Kamera açılamadı!")
return
detector = TargetDetector()
print("[BİLGİ] Hedef tespit testi başladı. Çıkış için 'Q' tuşuna basın.")
while True:
ret, frame = cap.read()
if not ret:
print("[HATA] Kameradan görüntü alınamıyor.")
break
enemy, friendly = detector.detect(frame)
if enemy:
x, y, w, h = enemy["bbox"]
cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
cv2.putText(frame, "DUSMAN (MAVI)", (x, max(20, y - 8)),
cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
if friendly:
x, y, w, h = friendly["bbox"]
cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
cv2.putText(frame, "DOST (KIRMIZI)", (x, max(20, y - 8)),
cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)
cv2.imshow("Savunma Istasyonu - Tespit Testi", frame)
if cv2.waitKey(1) & 0xFF == ord("q"):
break
cap.release()
cv2.destroyAllWindows()
if __name__ == "__main__":
main()
