from typing import Dict, Optional

class DecisionEngine:
    STATUS_ENEMY_LOCKED = "ENEMY_LOCKED"
    STATUS_FRIENDLY_WARNING = "FRIENDLY_WARNING"
    STATUS_SCANNING = "SCANNING"

    def evaluate(
        self,
        enemy: Optional[Dict],
        friendly: Optional[Dict],
    ) -> Dict:
        if enemy is not None:
            return {
                "status": self.STATUS_ENEMY_LOCKED,
                "priority": 1,
                "laser_active": True,
                "audio_warning": False,
                "active_target": enemy,
                "enemy": enemy,
                "friendly": friendly,
                "banner_text": "DUSMAN [KILIT] - SANAL LAZER AKTIF",
            }

        if friendly is not None:
            return {
                "status": self.STATUS_FRIENDLY_WARNING,
                "priority": 2,
                "laser_active": False,
                "audio_warning": True,
                "active_target": friendly,
                "enemy": None,
                "friendly": friendly,
                "banner_text": "DOST [GUVENLI] - SESLI IKAZ AKTIF",
            }

        return {
            "status": self.STATUS_SCANNING,
            "priority": 3,
            "laser_active": False,
            "audio_warning": False,
            "active_target": None,
            "enemy": None,
            "friendly": None,
            "banner_text": "TARAMA MODU - HEDEF ARANIYOR",
        }
