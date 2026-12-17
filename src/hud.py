import cv2


class DefenseHUD:
   

    def __init__(self):
        self.colors = {
            "ENEMY_LOCKED": (0, 0, 255),        # Kırmızı (Tehdit / Lazer)
            "FRIENDLY_WARNING": (0, 255, 255),  # Sarı (Dost Uyarı)
            "SCANNING": (0, 255, 0),            # Yeşil (Tarama)
        }

    def draw_center_reticle(self, frame):
       
        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2
        color = (200, 200, 200)
        cv2.line(frame, (cx - 18, cy), (cx + 18, cy), color, 1)
        cv2.line(frame, (cx, cy - 18), (cx, cy + 18), color, 1)
        cv2.circle(frame, (cx, cy), 26, color, 1)

        # Taktik ekran köşe çizgileri (17 Aralık HUD detayı)
        m = 20
        l = 22
        cv2.line(frame, (m, 46), (m + l, 46), color, 2)
        cv2.line(frame, (m, 46), (m, 46 + l), color, 2)
        cv2.line(frame, (w - m, 46), (w - m - l, 46), color, 2)
        cv2.line(frame, (w - m, 46), (w - m, 46 + l), color, 2)
        cv2.line(frame, (m, h - 44), (m + l, h - 44), color, 2)
        cv2.line(frame, (m, h - 44), (m, h - 44 - l), color, 2)
        cv2.line(frame, (w - m, h - 44), (w - m - l, h - 44), color, 2)
        cv2.line(frame, (w - m, h - 44), (w - m, h - 44 - l), color, 2)

    def draw_target(self, frame, target, status):
       
        if target is None:
            return

        fh, fw = frame.shape[:2]
        color = self.colors.get(status, (255, 255, 255))
        x, y, w, h = target["bbox"]
        cx, cy = int(target["center"][0]), int(target["center"][1])

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        label = "DUSMAN [KILIT]" if status == "ENEMY_LOCKED" else "DOST [GUVENLI]"
        cv2.putText(frame, f"{label} ({cx}, {cy})", (x, max(54, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, color, 2)

        if status == "ENEMY_LOCKED":
            cv2.line(frame, (fw // 2, fh // 2), (cx, cy), (0, 0, 255), 2)
            cv2.circle(frame, (cx, cy), 7, (0, 0, 255), -1)
            cv2.circle(frame, (cx, cy), 18, (0, 0, 255), 2)
        elif status == "FRIENDLY_WARNING":
            cv2.circle(frame, (cx, cy), 6, color, -1)
            cv2.rectangle(frame, (0, fh - 36), (fw, fh), (0, 140, 255), -1)