# asr.py — Free offline speech recognition using Vosk
# No API key needed. Works 100% offline.
# Supports Bengali (bn) and English (en)

import os
import json
import queue
import threading
import urllib.request
import zipfile

import sounddevice as sd
from vosk import Model, KaldiRecognizer


# ── Auto-download Vosk models if missing ────────────────────────
VOSK_MODELS = {
    "bengali": {
        "url":    "https://alphacephei.com/vosk/models/vosk-model-small-bn-0.9.zip",
        "folder": "models/vosk-model-small-bn-0.9",
        "zip":    "models/vosk-model-small-bn-0.9.zip",
    },
    "english": {
        "url":    "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip",
        "folder": "models/vosk-model-small-en-us-0.15",
        "zip":    "models/vosk-model-small-en-us-0.15.zip",
    },
}


def download_model(lang: str):
    info = VOSK_MODELS[lang]
    os.makedirs("models", exist_ok=True)

    if os.path.exists(info["folder"]):
        return info["folder"]

    print(f"[ASR] Downloading {lang} model (~50MB)... please wait")
    urllib.request.urlretrieve(info["url"], info["zip"])

    print(f"[ASR] Extracting {lang} model...")
    with zipfile.ZipFile(info["zip"], "r") as z:
        z.extractall("models/")
    os.remove(info["zip"])

    print(f"[ASR] {lang} model ready.")
    return info["folder"]


class BilingualASR:
    """
    Offline bilingual ASR using Vosk.
    Tries Bengali first, then English.
    Runs in a background thread — call listen() to get text.
    """

    SAMPLE_RATE = 16000

    def __init__(self, mic_device=None):
        self.mic_device = mic_device
        self._audio_queue = queue.Queue()

        # Load Bengali model
        bn_path = download_model("bengali")
        en_path = download_model("english")

        print("[ASR] Loading Bengali model...")
        self._model_bn = Model(bn_path)
        print("[ASR] Loading English model...")
        self._model_en = Model(en_path)
        print("[ASR] Ready.")

    def _audio_callback(self, indata, frames, time, status):
        """Called by sounddevice for each audio chunk."""
        self._audio_queue.put(bytes(indata))

    def listen(self, timeout: float = 8.0) -> str | None:
        """
        Listen for one utterance and return transcribed text.
        Returns None if nothing was heard within timeout.
        """
        rec_bn = KaldiRecognizer(self._model_bn, self.SAMPLE_RATE)
        rec_en = KaldiRecognizer(self._model_en, self.SAMPLE_RATE)

        # Clear queue
        while not self._audio_queue.empty():
            self._audio_queue.get_nowait()

        print("[ASR] Listening... (speak now)")

        collected_bn = []
        collected_en = []

        with sd.RawInputStream(
            samplerate=self.SAMPLE_RATE,
            blocksize=8000,
            device=self.mic_device,
            dtype="int16",
            channels=1,
            callback=self._audio_callback,
        ):
            import time as _time
            start = _time.time()
            silence_frames = 0

            while _time.time() - start < timeout:
                try:
                    data = self._audio_queue.get(timeout=0.5)
                except queue.Empty:
                    silence_frames += 1
                    if silence_frames > 4:   # 2 seconds silence → done
                        break
                    continue

                silence_frames = 0

                # Feed to both recognizers
                if rec_bn.AcceptWaveform(data):
                    result = json.loads(rec_bn.Result())
                    text = result.get("text", "").strip()
                    if text:
                        collected_bn.append(text)

                if rec_en.AcceptWaveform(data):
                    result = json.loads(rec_en.Result())
                    text = result.get("text", "").strip()
                    if text:
                        collected_en.append(text)

        # Get final partial results
        final_bn = json.loads(rec_bn.FinalResult()).get("text", "").strip()
        final_en = json.loads(rec_en.FinalResult()).get("text", "").strip()

        if final_bn:
            collected_bn.append(final_bn)
        if final_en:
            collected_en.append(final_en)

        text_bn = " ".join(collected_bn).strip()
        text_en = " ".join(collected_en).strip()

        # Return whichever has more content
        # Bengali text tends to be shorter in Vosk small model
        # Prefer Bengali if it has any output
        if text_bn:
            print(f"[ASR] Bengali: '{text_bn}'")
            return text_bn
        if text_en:
            print(f"[ASR] English: '{text_en}'")
            return text_en

        print("[ASR] Nothing heard.")
        return None


# ── Quick test ───────────────────────────────────────────────────
if __name__ == "__main__":
    asr = BilingualASR()
    while True:
        text = asr.listen()
        if text:
            print(f"You said: {text}")
        print("---")
