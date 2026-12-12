import threading
import time
import pyttsx3
class AudioManager:
    """Kamera akışını dondurmadan, bekleme süreli (cooldown) sesli ikaz üretir."""
    def __init__(self, rate=160, cooldown=4.0):
        self.rate = rate
        self.cooldown = cooldown
        self.muted = False
        self._last_spoken = 0.0
        self._lock = threading.Lock()
    def _speak_worker(self, message):
        with self._lock:
            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", self.rate)
                engine.say(message)
                engine.runAndWait()
                engine.stop()
            except Exception as exc:
                print(f"[SES HATASI] {exc}")
    def warn(self, message="Burası askeri alandır, derhal uzaklaşın!"):
        """Cooldown süresi dolduysa ayrı bir thread üzerinde sesli uyarı verir."""
        if self.muted:
            return
        now = time.time()
        if now - self._last_spoken < self.cooldown:
            return
        self._last_spoken = now
        thread = threading.Thread(target=self._speak_worker, args=(message,), 
daemon=True)
        thread.start()
    def toggle_mute(self):
        self.muted = not self.muted
        return self.muted
if __name__ == "__main__":
    audio = AudioManager(cooldown=4.0)
    audio.warn()
    time.sleep(5)