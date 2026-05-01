"""Standalone mic test. Run this to verify your microphone is being picked up
by sounddevice with the same configuration Jarvis uses.

    python jarvis/mic_test.py

Speak normally. You should see bars and amplitude numbers. Compare against
SILENCE_THRESHOLD (default 250) — your voice peak should comfortably exceed it.
"""
import sys
import time
import numpy as np
import sounddevice as sd

DURATION = 5.0
SR = 16000

print(f"  Default mic : {sd.query_devices(kind='input')['name']}")
print(f"  Listening for {DURATION:.0f}s — speak normally...")
print()

chunk = int(SR * 0.1)
peaks = []
threshold = 250

with sd.InputStream(samplerate=SR, channels=1, dtype="int16") as stream:
    n_chunks = int(DURATION / 0.1)
    for i in range(n_chunks):
        data, _ = stream.read(chunk)
        amp = float(np.abs(data).mean())
        peaks.append(amp)
        bar_len = min(60, int(amp / 50))
        bar = "█" * bar_len
        marker = " <- threshold" if amp < threshold and i % 3 == 0 else ""
        sys.stdout.write(f"\r  {int(amp):5d}  {bar:<60}{marker}")
        sys.stdout.flush()
        time.sleep(0)
sys.stdout.write("\n\n")

avg = sum(peaks) / len(peaks)
mx = max(peaks)
above = sum(1 for p in peaks if p > threshold)

print(f"  avg : {avg:5.0f}")
print(f"  peak: {mx:5.0f}")
print(f"  frames above threshold ({threshold}): {above}/{len(peaks)}")
print()

if mx < 100:
    print("  *** Very quiet. Likely the mic isn't capturing your voice. Check:")
    print("      - Windows: Settings → System → Sound → Input → make sure")
    print("        the right mic is selected and 'mic boost' / volume is up.")
    print("      - That the mic isn't muted (hardware mute switch on laptop?).")
elif mx < threshold:
    print(f"  *** Below threshold ({threshold}). Lower SILENCE_THRESHOLD in")
    print(f"      jarvis/config.py to ~{int(mx * 0.5)} or boost mic gain in Windows.")
elif above < 5:
    print("  *** Spiked above threshold but only briefly. Either you didn't speak")
    print("      enough, or the mic is too quiet. Try a quieter SILENCE_THRESHOLD.")
else:
    print("  ✓ Mic levels look fine for Jarvis.")
