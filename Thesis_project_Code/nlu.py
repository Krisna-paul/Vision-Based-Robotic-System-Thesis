# nlu.py — Intent classification + slot filling using YOUR trained MuRIL model
# Completely free, runs offline using ONNX Runtime.
# Load from the MuRIL_ONNX/ folder exported from your Colab training.

import json
import re
import os
import numpy as np

import onnxruntime as ort
from transformers import AutoTokenizer

from config import (
    MURIL_MODEL_PATH,
    LABEL_MAP_PATH,
    INTENT_LABELS,
    BENGALI_COLORS,
)


class MuRILNLU:
    """
    Runs your fine-tuned MuRIL model (ONNX) for:
    1. Intent classification (5 classes)
    2. Slot extraction (object_color, target_color, direction)

    No internet needed. No API key needed.
    """

    # All color words (English)
    COLORS = [
        "red", "green", "blue", "yellow", "orange",
        "white", "black", "purple",
    ]

    # Direction keywords
    DIRECTIONS = {
        "forward":  ["forward", "ahead", "সামনে", "samne", "সামনের দিকে"],
        "backward": ["backward", "back", "পিছনে", "pichone"],
        "left":     ["left", "বামে", "bame", "বাম"],
        "right":    ["right", "ডানে", "dane", "ডান"],
    }

    def __init__(self):
        # ── Load label map ──────────────────────────────────────
        if os.path.exists(LABEL_MAP_PATH):
            with open(LABEL_MAP_PATH) as f:
                raw = json.load(f)
            # label_map.json format: {"0": "move_robot", "1": "pick_and_place", ...}
            self._label_map = {int(k): v for k, v in raw.items()}
        else:
            # Fallback: use config order
            self._label_map = {i: label for i, label in enumerate(INTENT_LABELS)}
            print("[NLU] Warning: label_map.json not found — using config order.")

        # ── Load tokenizer ──────────────────────────────────────
        tokenizer_path = MURIL_MODEL_PATH
        print(f"[NLU] Loading tokenizer from {tokenizer_path}...")
        self._tokenizer = AutoTokenizer.from_pretrained(
            tokenizer_path,
            local_files_only=True,
        )

        # ── Load ONNX model ─────────────────────────────────────
        onnx_path = os.path.join(MURIL_MODEL_PATH, "model.onnx")
        if not os.path.exists(onnx_path):
            raise FileNotFoundError(
                f"[NLU] ONNX model not found at {onnx_path}\n"
                "Copy your MuRIL_ONNX/ folder from Google Drive to models/MuRIL/"
            )

        print(f"[NLU] Loading ONNX model from {onnx_path}...")
        sess_opts = ort.SessionOptions()
        sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self._session = ort.InferenceSession(
            onnx_path,
            sess_options=sess_opts,
            providers=["CPUExecutionProvider"],
        )
        self._input_names = [i.name for i in self._session.get_inputs()]
        print("[NLU] MuRIL ready.")

    def _translate_bengali_colors(self, text: str) -> str:
        """Replace Bengali color words with English equivalents."""
        for bn, en in BENGALI_COLORS.items():
            text = text.replace(bn, en)
        return text

    def _extract_intent(self, text: str) -> tuple[str, float]:
        """Run ONNX model to get intent label + confidence."""
        inputs = self._tokenizer(
            text,
            return_tensors="np",
            padding="max_length",
            truncation=True,
            max_length=128,
        )

        # Build feed dict — only pass inputs the model expects
        feed = {}
        for name in self._input_names:
            if name in inputs:
                feed[name] = inputs[name].astype(np.int64)

        logits = self._session.run(None, feed)[0]  # shape: (1, num_classes)
        probs  = self._softmax(logits[0])
        idx    = int(np.argmax(probs))
        conf   = float(probs[idx])
        label  = self._label_map.get(idx, "stop")
        return label, conf

    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        e = np.exp(x - np.max(x))
        return e / e.sum()

    def _extract_slots(self, text: str) -> dict:
        """Rule-based slot extraction from text (after color translation)."""
        slots = {
            "object_color": None,
            "target_color": None,
            "direction":    None,
            "duration":     None,
        }

        # Find all color mentions in order
        found_colors = [c for c in self.COLORS if c in text.lower()]

        if len(found_colors) >= 1:
            slots["object_color"] = found_colors[0]
        if len(found_colors) >= 2:
            slots["target_color"] = found_colors[1]

        # Direction
        text_lower = text.lower()
        for direction, keywords in self.DIRECTIONS.items():
            if any(kw in text_lower for kw in keywords):
                slots["direction"] = direction
                break

        # Duration (e.g. "3 second", "2 sec")
        m = re.search(r"(\d+\.?\d*)\s*(second|sec|s\b)", text_lower)
        if m:
            slots["duration"] = float(m.group(1))

        return slots

    def parse(self, text: str) -> dict:
        """
        Main entry point.
        Returns: {
            intent, confidence,
            object_color, target_color, direction, duration,
            raw_text
        }
        """
        if not text or not text.strip():
            return {"intent": "stop", "confidence": 1.0,
                    "object_color": None, "target_color": None,
                    "direction": None, "duration": None, "raw_text": ""}

        # Translate Bengali colors to English for slot extraction
        translated = self._translate_bengali_colors(text)

        intent, conf = self._extract_intent(text)     # original text for model
        slots        = self._extract_slots(translated) # translated for slots

        result = {
            "intent":       intent,
            "confidence":   round(conf, 4),
            "object_color": slots["object_color"],
            "target_color": slots["target_color"],
            "direction":    slots["direction"],
            "duration":     slots["duration"],
            "raw_text":     text,
        }
        print(f"[NLU] {result}")
        return result


# ── Quick test ───────────────────────────────────────────────────
if __name__ == "__main__":
    nlu = MuRILNLU()
    test_commands = [
        "pick the red ball",
        "লাল ball টা তুলে blue bowl এ রাখো",
        "forward jao 2 second",
        "stop koro",
        "place it in the green container",
    ]
    for cmd in test_commands:
        result = nlu.parse(cmd)
        print(f"  → intent={result['intent']}  conf={result['confidence']:.2f}  "
              f"obj={result['object_color']}  tgt={result['target_color']}  "
              f"dir={result['direction']}")
        print()
