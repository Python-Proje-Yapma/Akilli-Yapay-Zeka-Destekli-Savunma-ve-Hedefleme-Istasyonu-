import threading
import time
from typing import Optional

from src import config

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

class AudioManager:
    def __init__(
        self,
        warning_text: str = config.FRIENDLY_WARNING_TEXT,
        cooldown_seconds: float = config.AUDIO_COOLDOWN_SECONDS,
        rate: int = config.AUDIO_RATE,
        muted: bool = False,
        enabled: bool = True,
    ) -> None:
        self.warning_text = warning_text
        self.cooldown_seconds = float(cooldown_seconds)
        self.rate = int(rate)
        self.muted = bool(muted)
        self.enabled = bool(enabled)

        self._lock = threading.Lock()
        self._is_speaking = False
        self._last_spoken_time = 0.0

    @property
    def is_muted(self) -> bool:
        return self.muted

    def toggle_mute(self) -> bool:
        with self._lock:
            self.muted = not self.muted
            return self.muted

    def _select_turkish_voice(self, engine) -> None:
        try:
            voices = engine.getProperty("voices") or []
            for voice in voices:
                voice_id = (getattr(voice, "id", "") or "").lower()
                voice_name = (getattr(voice, "name", "") or "").lower()
                if "tr" in voice_id or "turkish" in voice_name or "tolga" in voice_name:
                    engine.setProperty("voice", voice.id)
                    return
        except Exception:
            pass

    def _speak_worker(self, text: str) -> None:
        try:
            if pyttsx3 is None:
                print(f"[SES-SIM] {text}")
                return

            engine = pyttsx3.init()
            engine.setProperty("rate", self.rate)
            self._select_turkish_voice(engine)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as exc:
            print(f"[SES-UYARI] TTS motoru çalıştırılamadı ({exc}): {text}")
        finally:
            with self._lock:
                self._is_speaking = False
                self._last_spoken_time = time.monotonic()

    def trigger_warning(self, text: Optional[str] = None) -> bool:
        if not self.enabled:
            return False

        now = time.monotonic()
        with self._lock:
            if self.muted or self._is_speaking:
                return False
            if self._last_spoken_time > 0.0 and (now - self._last_spoken_time) < self.cooldown_seconds:
                return False
            self._is_speaking = True

        message = text if text is not None else self.warning_text
        worker = threading.Thread(
            target=self._speak_worker,
            args=(message,),
            name="DefenseAudioWorker",
            daemon=True,
        )
        worker.start()
        return True

    speak_warning = trigger_warning
