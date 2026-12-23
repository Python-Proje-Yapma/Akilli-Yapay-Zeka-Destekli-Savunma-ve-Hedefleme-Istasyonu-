from typing import Dict, Tuple

import cv2
import numpy as np

from src import config
from src.decision import DecisionEngine

class DefenseHUD:
    def __init__(self) -> None:
        self.font = cv2.FONT_HERSHEY_SIMPLEX

    @staticmethod
    def _draw_transparent_rect(
        frame: np.ndarray,
        pt1: Tuple[int, int],
        pt2: Tuple[int, int],
        color: Tuple[int, int, int],
        alpha: float = 0.65,
    ) -> None:
        h, w = frame.shape[:2]
        x1 = max(0, min(w, pt1[0]))
        y1 = max(0, min(h, pt1[1]))
        x2 = max(0, min(w, pt2[0]))
        y2 = max(0, min(h, pt2[1]))
        if x2 <= x1 or y2 <= y1:
            return

        roi = frame[y1:y2, x1:x2]
        overlay = np.full_like(roi, color, dtype=np.uint8)
        cv2.addWeighted(overlay, alpha, roi, 1.0 - alpha, 0, dst=roi)

    @staticmethod
    def _draw_corner_brackets(
        frame: np.ndarray,
        x: int,
        y: int,
        w: int,
        h: int,
        color: Tuple[int, int, int],
        length: int = 16,
        thickness: int = 2,
    ) -> None:
        seg = min(length, max(6, w // 4), max(6, h // 4))

        cv2.line(frame, (x, y), (x + seg, y), color, thickness)
        cv2.line(frame, (x, y), (x, y + seg), color, thickness)

        cv2.line(frame, (x + w, y), (x + w - seg, y), color, thickness)
        cv2.line(frame, (x + w, y), (x + w, y + seg), color, thickness)

        cv2.line(frame, (x, y + h), (x + seg, y + h), color, thickness)
        cv2.line(frame, (x, y + h), (x, y + h - seg), color, thickness)

        cv2.line(frame, (x + w, y + h), (x + w - seg, y + h), color, thickness)
        cv2.line(frame, (x + w, y + h), (x + w, y + h - seg), color, thickness)

    def _draw_center_reticle(self, frame: np.ndarray, status: str) -> None:
        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2

        if status == DecisionEngine.STATUS_ENEMY_LOCKED:
            reticle_color = config.COLOR_ENEMY
        elif status == DecisionEngine.STATUS_FRIENDLY_WARNING:
            reticle_color = config.COLOR_FRIENDLY
        else:
            reticle_color = config.COLOR_CROSSHAIR

        cv2.circle(frame, (cx, cy), 18, reticle_color, 1, cv2.LINE_AA)
        cv2.line(frame, (cx - 28, cy), (cx - 8, cy), reticle_color, 1, cv2.LINE_AA)
        cv2.line(frame, (cx + 8, cy), (cx + 28, cy), reticle_color, 1, cv2.LINE_AA)
        cv2.line(frame, (cx, cy - 28), (cx, cy - 8), reticle_color, 1, cv2.LINE_AA)
        cv2.line(frame, (cx, cy + 8), (cx, cy + 28), reticle_color, 1, cv2.LINE_AA)
        cv2.circle(frame, (cx, cy), 2, reticle_color, -1, cv2.LINE_AA)

        self._draw_corner_brackets(frame, 16, 48, w - 32, h - 128, config.COLOR_TEXT_MUTED, length=20, thickness=1)

    def _draw_enemy_lock(self, frame: np.ndarray, enemy: Dict, laser_active: bool) -> None:
        h, w = frame.shape[:2]
        frame_cx, frame_cy = w // 2, h // 2
        tx, ty = enemy["center"]
        x, y, bw, bh = enemy["bbox"]

        cv2.rectangle(frame, (x, y), (x + bw, y + bh), config.COLOR_ENEMY_DARK, 1)
        self._draw_corner_brackets(frame, x, y, bw, bh, config.COLOR_ENEMY, length=18, thickness=2)

        if laser_active:
            cv2.line(frame, (frame_cx, frame_cy), (tx, ty), config.COLOR_ENEMY, 2, cv2.LINE_AA)

        cv2.circle(frame, (tx, ty), 22, config.COLOR_ENEMY, 2, cv2.LINE_AA)
        cv2.circle(frame, (tx, ty), 10, config.COLOR_ENEMY, 1, cv2.LINE_AA)
        cv2.circle(frame, (tx, ty), 3, config.COLOR_ENEMY, -1, cv2.LINE_AA)

        label = f"DUSMAN [KILIT] ({tx},{ty})"
        (tw, _th), _ = cv2.getTextSize(label, self.font, 0.55, 2)
        label_x = max(8, min(x, w - tw - 8))
        label_y = max(58, y - 10)
        cv2.putText(frame, label, (label_x, label_y), self.font, 0.55, config.COLOR_ENEMY, 2, cv2.LINE_AA)

    def _draw_friendly_box(self, frame: np.ndarray, friendly: Dict) -> None:
        _h, w = frame.shape[:2]
        tx, ty = friendly["center"]
        x, y, bw, bh = friendly["bbox"]

        cv2.rectangle(frame, (x, y), (x + bw, y + bh), config.COLOR_FRIENDLY, 2)
        self._draw_corner_brackets(frame, x, y, bw, bh, config.COLOR_FRIENDLY, length=14, thickness=2)
        cv2.circle(frame, (tx, ty), 4, config.COLOR_FRIENDLY, -1, cv2.LINE_AA)

        label = f"DOST [GUVENLI] ({tx},{ty})"
        (tw, _th), _ = cv2.getTextSize(label, self.font, 0.55, 2)
        label_x = max(8, min(x, w - tw - 8))
        label_y = max(58, y - 10)
        cv2.putText(frame, label, (label_x, label_y), self.font, 0.55, config.COLOR_FRIENDLY, 2, cv2.LINE_AA)

    def _draw_top_status_bar(self, frame: np.ndarray, decision: Dict) -> None:
        w = frame.shape[1]
        status = decision["status"]

        if status == DecisionEngine.STATUS_ENEMY_LOCKED:
            accent = config.COLOR_ENEMY
        elif status == DecisionEngine.STATUS_FRIENDLY_WARNING:
            accent = config.COLOR_FRIENDLY
        else:
            accent = config.COLOR_SCANNING

        self._draw_transparent_rect(frame, (0, 0), (w, 38), config.COLOR_HUD_BG, alpha=0.72)
        cv2.line(frame, (0, 38), (w, 38), accent, 2)

        cv2.circle(frame, (18, 19), 6, accent, -1, cv2.LINE_AA)
        cv2.putText(
            frame,
            f"DURUM: {status}",
            (32, 24),
            self.font,
            0.58,
            accent,
            2,
            cv2.LINE_AA,
        )

        banner = decision.get("banner_text", "")
        text_size, _ = cv2.getTextSize(banner, self.font, 0.48, 1)
        cv2.putText(
            frame,
            banner,
            (max(240, w - text_size[0] - 14), 23),
            self.font,
            0.48,
            config.COLOR_TEXT_LIGHT,
            1,
            cv2.LINE_AA,
        )

    def _draw_friendly_warning_strip(self, frame: np.ndarray) -> None:
        h, w = frame.shape[:2]
        self._draw_transparent_rect(frame, (0, h - 74), (w, h - 42), (0, 140, 180), alpha=0.78)
        msg = "UYARI: DOST UNSUR ALGILANDI - LAZER GUVENLIK NEDENIYLE KAPALI"
        text_size, _ = cv2.getTextSize(msg, self.font, 0.48, 2)
        tx = max(10, (w - text_size[0]) // 2)
        cv2.putText(frame, msg, (tx, h - 53), self.font, 0.48, (255, 255, 255), 2, cv2.LINE_AA)

    def _draw_bottom_telemetry_bar(
        self,
        frame: np.ndarray,
        fps: float,
        pan: int,
        tilt: int,
        laser_active: bool,
        muted: bool,
        debug_mode: bool,
    ) -> None:
        h, w = frame.shape[:2]
        self._draw_transparent_rect(frame, (0, h - 40), (w, h), config.COLOR_HUD_BG, alpha=0.78)
        cv2.line(frame, (0, h - 40), (w, h - 40), (70, 82, 96), 1)

        ses_text = "KAPALI" if muted else "ACIK"
        lazer_text = "AKTIF" if laser_active else "PASIF"
        telemetry = f"FPS:{fps:4.1f} | PAN:{pan:3d} | TILT:{tilt:3d} | LAZER:{lazer_text} | SES:{ses_text}"
        cv2.putText(
            frame,
            telemetry,
            (12, h - 22),
            self.font,
            0.46,
            config.COLOR_TEXT_LIGHT,
            1,
            cv2.LINE_AA,
        )

        debug_tag = "ON" if debug_mode else "OFF"
        hints = f"[Q] Cikis  [M] Ses  [D] Debug:{debug_tag}  [S] Foto"
        cv2.putText(
            frame,
            hints,
            (12, h - 6),
            self.font,
            0.40,
            config.COLOR_TEXT_MUTED,
            1,
            cv2.LINE_AA,
        )

    def render(
        self,
        frame: np.ndarray,
        decision: Dict,
        fps: float,
        pan: int,
        tilt: int,
        muted: bool = False,
        debug_mode: bool = False,
    ) -> np.ndarray:
        canvas = frame.copy()
        status = decision["status"]

        self._draw_center_reticle(canvas, status)

        if decision.get("friendly") is not None:
            self._draw_friendly_box(canvas, decision["friendly"])

        if decision.get("enemy") is not None:
            self._draw_enemy_lock(canvas, decision["enemy"], bool(decision.get("laser_active", False)))

        if status == DecisionEngine.STATUS_FRIENDLY_WARNING:
            self._draw_friendly_warning_strip(canvas)

        self._draw_top_status_bar(canvas, decision)
        self._draw_bottom_telemetry_bar(
            canvas,
            fps=fps,
            pan=pan,
            tilt=tilt,
            laser_active=bool(decision.get("laser_active", False)),
            muted=muted,
            debug_mode=debug_mode,
        )
        return canvas
