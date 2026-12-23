import argparse
import os
import time
from datetime import datetime
from typing import Optional, Tuple

import cv2
import numpy as np

from src import config
from src.audio_manager import AudioManager
from src.decision import DecisionEngine
from src.detector import TargetDetector
from src.hud import DefenseHUD
from src.logger import EventLogger
from src.mock_serial import MockSerialController
from src.tracker import Tracker

class DefenseStationApp:
    def __init__(
        self,
        camera_source=None,
        enable_audio: bool = True,
        verbose_serial: bool = False,
        start_debug: bool = False,
    ) -> None:
        self.camera_source = config.get_camera_source() if camera_source is None else camera_source
        self.debug_mode = bool(start_debug)

        self.detector = TargetDetector()
        self.tracker = Tracker(frame_width=config.FRAME_WIDTH, frame_height=config.FRAME_HEIGHT)
        self.decision_engine = DecisionEngine()
        self.hud = DefenseHUD()
        self.audio = AudioManager(enabled=enable_audio)
        self.serial = MockSerialController(verbose=verbose_serial)
        self.logger = EventLogger()

        self._fps_ema: float = 0.0
        self._last_frame_time: Optional[float] = None

    def _update_fps(self) -> float:
        now = time.perf_counter()
        if self._last_frame_time is None:
            self._last_frame_time = now
            return 0.0

        dt = max(1e-6, now - self._last_frame_time)
        self._last_frame_time = now
        instant_fps = 1.0 / dt
        if self._fps_ema == 0.0:
            self._fps_ema = instant_fps
        else:
            self._fps_ema = 0.85 * self._fps_ema + 0.15 * instant_fps
        return self._fps_ema

    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, dict, dict]:
        resized = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
        fps = self._update_fps()

        enemy, friendly, masks = self.detector.detect(resized)

        decision = self.decision_engine.evaluate(enemy=enemy, friendly=friendly)

        track_target = decision["enemy"] if decision["laser_active"] else None
        track_state = self.tracker.update(track_target)
        pan, tilt = track_state["pan"], track_state["tilt"]

        self.serial.send_command(pan=pan, tilt=tilt, laser_active=decision["laser_active"])

        if decision["audio_warning"]:
            self.audio.trigger_warning()

        active_target = decision["active_target"]
        target_center = active_target["center"] if active_target is not None else None
        self.logger.log_event(
            status=decision["status"],
            target_center=target_center,
            laser_active=decision["laser_active"],
            pan=pan,
            tilt=tilt,
        )

        hud_frame = self.hud.render(
            frame=resized,
            decision=decision,
            fps=fps,
            pan=pan,
            tilt=tilt,
            muted=self.audio.is_muted,
            debug_mode=self.debug_mode,
        )
        return hud_frame, decision, masks

    @staticmethod
    def save_snapshot(frame: np.ndarray) -> str:
        os.makedirs(config.SNAPSHOT_DIR, exist_ok=True)
        filename = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(config.SNAPSHOT_DIR, filename)
        cv2.imwrite(filepath, frame)
        print(f"[KAYIT] Ekran görüntüsü kaydedildi: {filepath}")
        return filepath

    def _close_debug_windows(self) -> None:
        for win_name in (config.DEBUG_BLUE_WINDOW, config.DEBUG_RED_WINDOW):
            try:
                cv2.destroyWindow(win_name)
            except cv2.error:
                pass

    def run(self) -> None:
        print(f"[SISTEM] PC Webcam açılıyor (kamera indeksi: {self.camera_source})")
        cap = cv2.VideoCapture(self.camera_source)
        if not cap.isOpened():
            print(f"[HATA] PC Webcam açılamadı (indeks: {self.camera_source}).")
            print("       Kameranın başka bir uygulamada kullanılmadığından emin olun veya --camera 1 deneyin.")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

        print("[SISTEM] Akıllı Savunma İstasyonu AKTİF.")
        print("         Kısayollar: [Q] Çıkış | [M] Ses Aç/Kapat | [D] Debug Maske | [S] Fotoğraf")

        consecutive_failures = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret or frame is None:
                    consecutive_failures += 1
                    if consecutive_failures >= config.MAX_CONSECUTIVE_READ_FAILURES:
                        print("[HATA] Kamera akışı kesildi. Sistem güvenli şekilde kapatılıyor.")
                        break
                    time.sleep(0.03)
                    continue

                consecutive_failures = 0
                hud_frame, _decision, masks = self.process_frame(frame)
                cv2.imshow(config.WINDOW_NAME, hud_frame)

                if self.debug_mode and masks:
                    cv2.imshow(config.DEBUG_BLUE_WINDOW, masks["blue"])
                    cv2.imshow(config.DEBUG_RED_WINDOW, masks["red"])

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q")):
                    print("[SISTEM] Kullanıcı çıkış istedi.")
                    break
                elif key in (ord("m"), ord("M")):
                    muted = self.audio.toggle_mute()
                    print(f"[SES] Sesli ikaz durumu: {'KAPALI (SESSIZ)' if muted else 'ACIK'}")
                elif key in (ord("d"), ord("D")):
                    self.debug_mode = not self.debug_mode
                    if not self.debug_mode:
                        self._close_debug_windows()
                    print(f"[DEBUG] Maske pencereleri: {'ACIK' if self.debug_mode else 'KAPALI'}")
                elif key in (ord("s"), ord("S")):
                    self.save_snapshot(hud_frame)
        finally:
            self.serial.close()
            cap.release()
            cv2.destroyAllWindows()
            print("[SISTEM] Taret merkeze alındı, kaynaklar serbest bırakıldı. Güle güle.")

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Akıllı Yapay Zeka Destekli Savunma ve Hedefleme İstasyonu (PC Simülasyonu)"
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=None,
        help="PC Webcam indeksi (varsayılan: 0; harici USB kamera için 1 denenebilir).",
    )
    parser.add_argument(
        "--no-audio",
        action="store_true",
        help="TTS sesli ikaz modülünü tamamen devre dışı bırakır.",
    )
    parser.add_argument(
        "--verbose-serial",
        action="store_true",
        help="Simüle edilen <PAN:..,TILT:..,LASER:..> paketlerini terminale yazdırır.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Başlangıçta HSV debug maske pencerelerini açık başlatır.",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    source = args.camera if args.camera is not None else config.get_camera_source()

    app = DefenseStationApp(
        camera_source=source,
        enable_audio=not args.no_audio,
        verbose_serial=args.verbose_serial,
        start_debug=args.debug,
    )
    app.run()

if __name__ == "__main__":
    main()
