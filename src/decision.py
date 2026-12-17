class DecisionEngine:

    WARNING_MESSAGE = "Burası askeri alandır, derhal uzaklaşın!"

    def evaluate(self, enemy, friendly):
        # 1. Öncelik: Mavi Unsur (Düşman / FPV Dron) -> Lazer Kilitlenir
        if enemy is not None:
            return {
                "status": "ENEMY_LOCKED",
                "target": enemy,
                "laser_active": True,
                "audio_warning": False,
                "warning_text": None,
            }

        # 2. Öncelik: Kırmızı Unsur (Dost) -> Güvenli Bölge + Sesli İkaz
        if friendly is not None:
            return {
                "status": "FRIENDLY_WARNING",
                "target": friendly,
                "laser_active": False,
                "audio_warning": True,
                "warning_text": self.WARNING_MESSAGE,
            }

        # 3. Durum: Hedef Yok -> Tarama Modu
        return {
            "status": "SCANNING",
            "target": None,
            "laser_active": False,
            "audio_warning": False,
            "warning_text": None,
        }


if __name__ == "__main__":
    engine = DecisionEngine()
    print("Boş kare:", engine.evaluate(None, None))
    print("Sadece dost:", engine.evaluate(None, {"center": (200, 150)}))
    print("İkisi birden:", engine.evaluate({"center": (320, 240)}, {"center": (200, 150)}))