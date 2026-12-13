class VirtualPanTilt:
    """Hedef piksel koordinatlarini 0-180 derece sanal servo acilarina cevirir."""
    def __init__(self, frame_width=640, frame_height=480):
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.pan_angle = 90
        self.tilt_angle = 90
    def map_to_angles(self, cx, cy):
        """(cx, cy) koordinatini (pan, tilt) acilarina haritalar."""
        cx = max(0, min(cx, self.frame_width))
        cy = max(0, min(cy, self.frame_height))
        self.pan_angle = int((cx / self.frame_width) * 180)
        self.tilt_angle = int((1.0 - (cy / self.frame_height)) * 180)
        return self.pan_angle, self.tilt_angle
    def reset_center(self):
        """Hedef yoksa tareti merkeze (90, 90) dondurur."""
        self.pan_angle = 90
        self.tilt_angle = 90
        return self.pan_angle, self.tilt_angle
if __name__ == "__main__":
    tracker = VirtualPanTilt(640, 480)
    print("Merkez testi:", tracker.map_to_angles(320, 240))
    print("Sol ust testi:", tracker.map_to_angles(0, 0))