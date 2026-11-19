"""Supertonic, as one of OpenJarvis' text-to-speech backends: Kavat's voice.

Supertonic-3 runs on the processor through ONNX Runtime, on this machine. Its model is a
folder the system brings, /usr/share/kavat/agent/voice/supertonic3: nothing is fetched when
it is first used, and with the folder missing the backend says it is not available
instead of going to the network for it. The voice is one of its own ten, M1 to M5 and F1
to F5; Kavat's is F2.
"""

from __future__ import annotations

import io
import os
import threading
from pathlib import Path
from typing import Any, List

from openjarvis.core.registry import TTSRegistry
from openjarvis.speech.tts import TTSBackend, TTSResult

MODEL = Path(os.environ.get("KAVAT_VOICE_MODEL", "/usr/share/kavat/agent/voice/supertonic3"))
VOICE = "F2"
# how many steps the voice is made in: more is cleaner and slower
STEPS = 12


@TTSRegistry.register("supertonic")
class SupertonicBackend(TTSBackend):
    """Supertonic-3: local, on the processor, from the system's own copy of the model."""

    backend_id = "supertonic"

    def __init__(self) -> None:
        self._tts: Any | None = None
        self._one_at_a_time = threading.Lock()

    def _loaded(self) -> Any:
        if self._tts is None:
            from supertonic import TTS

            self._tts = TTS(model="supertonic-3", model_dir=MODEL, auto_download=False)
        return self._tts

    def synthesize(self, text: str, *, voice_id: str = "", speed: float = 1.0, output_format: str = "wav") -> TTSResult:
        import soundfile

        with self._one_at_a_time:
            tts = self._loaded()
            voice = voice_id if voice_id in tts.voice_style_names else VOICE
            wav, duration = tts.synthesize(text, voice_style=tts.get_voice_style(voice), total_steps=STEPS, speed=speed or 1.0, lang="en")
            written = io.BytesIO()
            soundfile.write(written, wav.squeeze(), tts.sample_rate, format="WAV", subtype="PCM_16")
            return TTSResult(audio=written.getvalue(), format="wav", duration_seconds=float(duration.sum()), voice_id=voice, sample_rate=tts.sample_rate)

    def available_voices(self) -> List[str]:
        return sorted(path.stem for path in (MODEL / "voice_styles").glob("*.json"))

    def health(self) -> bool:
        try:
            import supertonic  # noqa: F401
        except ImportError:
            return False
        return (MODEL / "onnx" / "vocoder.onnx").is_file() and (MODEL / "voice_styles" / f"{VOICE}.json").is_file()
