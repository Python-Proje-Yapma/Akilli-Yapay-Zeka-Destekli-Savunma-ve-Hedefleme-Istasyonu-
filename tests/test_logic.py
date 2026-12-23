import csv
import os
import tempfile
import unittest

import numpy as np

from src.decision import DecisionEngine
from src.detector import TargetDetector
from src.logger import EventLogger
from src.mock_serial import MockSerialController
from src.tracker import Tracker

class TestDefenseLogic(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = DecisionEngine()
        self.sample_enemy = {
            "label": "ENEMY",
            "center": (420, 200),
            "raw_center": (420, 200),
            "bbox": (380, 160, 80, 80),
            "area": 6400.0,
        }
        self.sample_friendly = {
            "label": "FRIENDLY",
            "center": (160, 300),
            "raw_center": (160, 300),
            "bbox": (120, 260, 80, 80),
            "area": 6400.0,
        }

    def test_enemy_priority_over_friendly(self) -> None:
        result = self.engine.evaluate(enemy=self.sample_enemy, friendly=self.sample_friendly)
        self.assertEqual(result["status"], DecisionEngine.STATUS_ENEMY_LOCKED)
        self.assertEqual(result["priority"], 1)
        self.assertTrue(result["laser_active"])
        self.assertFalse(result["audio_warning"])
        self.assertEqual(result["active_target"], self.sample_enemy)

    def test_friendly_warning_mode(self) -> None:
        result = self.engine.evaluate(enemy=None, friendly=self.sample_friendly)
        self.assertEqual(result["status"], DecisionEngine.STATUS_FRIENDLY_WARNING)
        self.assertEqual(result["priority"], 2)
        self.assertFalse(result["laser_active"])
        self.assertTrue(result["audio_warning"])
        self.assertEqual(result["active_target"], self.sample_friendly)

    def test_scanning_mode_when_no_target(self) -> None:
        result = self.engine.evaluate(enemy=None, friendly=None)
        self.assertEqual(result["status"], DecisionEngine.STATUS_SCANNING)
        self.assertEqual(result["priority"], 3)
        self.assertFalse(result["laser_active"])
        self.assertFalse(result["audio_warning"])
        self.assertIsNone(result["active_target"])

    def test_mock_serial_angle_clamping_and_packet_format(self) -> None:
        serial = MockSerialController(min_interval=0.0, verbose=False)

        pkt_clamped = serial.send_command(pan=-25, tilt=240, laser_active=True, force=True)
        self.assertEqual(pkt_clamped, "<PAN:0,TILT:180,LASER:1>")

        duplicate = serial.send_command(pan=0, tilt=180, laser_active=True, force=False)
        self.assertIsNone(duplicate)

        pkt_reset = serial.reset_turret()
        self.assertEqual(pkt_reset, "<PAN:90,TILT:90,LASER:0>")
        self.assertEqual(serial.last_packet, "<PAN:90,TILT:90,LASER:0>")

    def test_event_logger_csv_output_in_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = os.path.join(tmp_dir, "logs", "test_defense_log.csv")
            logger = EventLogger(log_file=csv_path, interval_seconds=60.0)

            wrote_first = logger.log_event(
                status=DecisionEngine.STATUS_ENEMY_LOCKED,
                target_center=(320, 240),
                laser_active=True,
                pan=90,
                tilt=90,
            )

            wrote_skip = logger.log_event(
                status=DecisionEngine.STATUS_ENEMY_LOCKED,
                target_center=(325, 240),
                laser_active=True,
                pan=91,
                tilt=90,
            )

            wrote_change = logger.log_event(
                status=DecisionEngine.STATUS_FRIENDLY_WARNING,
                target_center=(100, 120),
                laser_active=False,
                pan=90,
                tilt=90,
            )

            self.assertTrue(wrote_first)
            self.assertFalse(wrote_skip)
            self.assertTrue(wrote_change)

            with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))

            self.assertEqual(rows[0], EventLogger.CSV_HEADERS)
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[1][1], "ENEMY_LOCKED")
            self.assertEqual(rows[1][2:7], ["320", "240", "1", "90", "90"])
            self.assertEqual(rows[2][1], "FRIENDLY_WARNING")
            self.assertEqual(rows[2][4], "0")

    def test_tracker_angle_mapping_and_reset(self) -> None:
        tracker = Tracker(frame_width=640, frame_height=480, deadzone_px=0)

        center_state = tracker.update({"center": (320, 240)})
        self.assertEqual((center_state["pan"], center_state["tilt"]), (90, 90))

        top_right = tracker.update({"center": (640, 0)})
        self.assertEqual((top_right["pan"], top_right["tilt"]), (180, 180))

        bottom_left = tracker.update({"center": (0, 480)})
        self.assertEqual((bottom_left["pan"], bottom_left["tilt"]), (0, 0))

        reset_state = tracker.update(None)
        self.assertFalse(reset_state["locked"])
        self.assertEqual((reset_state["pan"], reset_state["tilt"]), (90, 90))

    def test_detector_identifies_synthetic_blue_and_red_targets(self) -> None:
        detector = TargetDetector(min_contour_area=800, smoothing_window=3)
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        frame[80:160, 100:180] = (255, 0, 0)
        frame[280:360, 440:520] = (0, 0, 255)

        enemy, friendly, masks = detector.detect(frame)
        self.assertIsNotNone(enemy)
        self.assertIsNotNone(friendly)
        self.assertIn("blue", masks)
        self.assertIn("red", masks)
        self.assertAlmostEqual(enemy["center"][0], 140, delta=4)
        self.assertAlmostEqual(enemy["center"][1], 120, delta=4)
        self.assertAlmostEqual(friendly["center"][0], 480, delta=4)
        self.assertAlmostEqual(friendly["center"][1], 320, delta=4)

if __name__ == "__main__":
    unittest.main()

