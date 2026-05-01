"""Standalone wake-word detection test. Run this to verify openWakeWord
recognises *your* "hey jarvis" — and to see what scores it actually produces.

    python jarvis/wake_test.py

Listens for 30 seconds. Say "hey jarvis" several times, varying volume and
distance. Watch the printed scores.
"""
import numpy as np
import sounddevice as sd
from openwakeword.utils import download_models
from openwakeword.model import Model

WAKE = "hey_jarvis_v0.1"
THRESHOLD = 0.5
DURATION_S = 30.0
SR = 16000
CHUNK = 1280  # 80 ms

print("  Ensuring openWakeWord models are downloaded...")
download_models()
print("  Loading wake model...")
m = Model(wakeword_models=[WAKE], inference_framework="onnx")

print()
print(f"  Listening {DURATION_S:.0f}s. Say 'hey jarvis' a few times — clearly,")
print(f"  at normal speaking volume. Scores >= {THRESHOLD} would fire the wake-word.")
print()

n_chunks = int(DURATION_S * SR / CHUNK)
peak_score = 0.0
peak_amp = 0.0
fires = 0

with sd.InputStream(samplerate=SR, channels=1, dtype="int16") as stream:
    for _ in range(n_chunks):
        data, _ = stream.read(CHUNK)
        amp = float(np.abs(data).mean())
        scores = m.predict(data[:, 0])
        score = float(scores.get(WAKE, 0.0))
        peak_score = max(peak_score, score)
        peak_amp = max(peak_amp, amp)
        if score > 0.1 or amp > 800:
            mark = " <- FIRE" if score >= THRESHOLD else ""
            print(f"  score={score:.3f}  amp={int(amp):5d}{mark}")
            if score >= THRESHOLD:
                fires += 1

print()
print(f"  Peak score in window : {peak_score:.3f}")
print(f"  Peak amplitude        : {int(peak_amp)}")
print(f"  Fires (score >= {THRESHOLD}): {fires}")
print()

if peak_score < 0.20:
    print("  *** Wake word never recognised. Possible causes:")
    print("      - Wrong mic selected (Settings -> System -> Sound -> Input).")
    print("      - Mic boost too low.")
    print("      - You may need to say it more clearly: HEY  JAR-vis.")
elif peak_score < THRESHOLD:
    suggested = max(0.2, peak_score - 0.05)
    print(f"  *** Peak score {peak_score:.2f} below threshold {THRESHOLD}.")
    print(f"      Lower WAKE_THRESHOLD in jarvis/config.py to {suggested:.2f} and try again.")
else:
    print("  ✓ Wake word detected — Jarvis should respond to 'hey jarvis'.")
