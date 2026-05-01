"""Startup sound, synthesised at boot. No external assets.

A 6-second evolving dark drone in G minor.
- Foundation: detuned G1/G2 chorus (sub + octave) — the "alive" layer
- Brooding bedrock: Gm chord emerges note-by-note (root → b3 → 5)
- Tension: pitch-drifting D2 slowly rises across the duration
- Atmosphere: heavily lowpassed noise running throughout
- Mystery: distant Bb3 with vibrato enters late, the "lone voice"
- Breathing: subtle ~0.35 Hz global AM wobble

No bell, no impact, no event. Mood, not punctuation.
"""
import numpy as np

_RNG = np.random.default_rng(42)  # deterministic noise


def _env(
    n: int,
    sr: int,
    *,
    start: float = 0.0,
    attack: float = 1.0,
    sustain_until: float = 4.5,
    fade_to: float = 6.0,
    attack_curve: float = 2.0,
    fade_curve: float = 1.5,
    peak: float = 1.0,
) -> np.ndarray:
    """0 → peak ramp from `start` to `start+attack`, hold to `sustain_until`, fade to 0 by `fade_to`."""
    env = np.zeros(n)
    s = min(int(start * sr), n)
    a = min(int((start + attack) * sr), n)
    h = min(int(sustain_until * sr), n)
    f = min(int(fade_to * sr), n)
    if a > s:
        env[s:a] = peak * np.linspace(0, 1, a - s) ** attack_curve
    if h > a:
        env[a:h] = peak
    if f > h:
        env[h:f] = peak * np.linspace(1, 0, f - h) ** fade_curve
    return env


def _build(sr: int = 44100) -> np.ndarray:
    total = 6.0
    t = np.linspace(0, total, int(sr * total), endpoint=False)
    n = len(t)

    # ─── Sub-bass: G1 (49 Hz), three detuned voices for slow chorus beating ──
    sub = (
        0.50 * np.sin(2 * np.pi * 49.00 * t + 0.0)
        + 0.42 * np.sin(2 * np.pi * 49.45 * t + 0.6)
        + 0.36 * np.sin(2 * np.pi * 48.55 * t + 1.3)
    )
    sub_env = _env(n, sr, attack=1.8, sustain_until=4.5, fade_to=6.0)

    # ─── Octave: G2 (98 Hz), detuned, enters slightly later ───────────────
    octave = (
        0.30 * np.sin(2 * np.pi * 98.00 * t + 0.4)
        + 0.22 * np.sin(2 * np.pi * 98.65 * t + 1.0)
        + 0.20 * np.sin(2 * np.pi * 97.30 * t + 1.7)
    )
    octave_env = _env(n, sr, start=0.6, attack=2.0, sustain_until=4.5, fade_to=6.0)

    # ─── Brooding Gm bedrock: minor 3rd (Bb2) emerges, then 5th (D3) ─────
    # The staggered intro is what gives the chord that "something is forming"
    # character — the dark interval (Bb2) appears first, then resolves to a
    # full Gm triad. This is the "earlier dark brooding" layer.
    minor3 = 0.22 * np.sin(2 * np.pi * 116.54 * t + 0.7)
    minor3_env = _env(n, sr, start=1.5, attack=1.5, sustain_until=4.5, fade_to=6.0)

    fifth = 0.16 * np.sin(2 * np.pi * 146.83 * t + 1.1)
    fifth_env = _env(n, sr, start=2.4, attack=1.4, sustain_until=4.5, fade_to=6.0)

    # ─── Drifting tension: D2 (73.4 Hz) with slow upward pitch bend ──────
    # Rises a quarter-tone over the duration. Felt subliminally as "gathering."
    drift = 1.0 + 0.012 * (t / total) ** 1.4
    rise = 0.18 * np.sin(2 * np.pi * 73.42 * drift * t + 0.4)
    rise_env = _env(n, sr, start=1.0, attack=2.0, sustain_until=4.5, fade_to=6.0)

    # ─── Distant high voice: Bb3 (233 Hz) with 4.5 Hz vibrato ────────────
    # The minor 3rd up an octave — mournful, "something out there."
    vibrato = 1.0 + 0.006 * np.sin(2 * np.pi * 4.5 * t)
    high = 0.09 * np.sin(2 * np.pi * 233.08 * vibrato * t + 1.2)
    high_env = _env(n, sr, start=3.2, attack=1.3, sustain_until=4.8, fade_to=6.0,
                    attack_curve=1.8, fade_curve=2.0)

    # ─── Atmospheric noise (filtered low — "breath") ──────────────────────
    noise = _RNG.standard_normal(n)
    kernel = np.ones(16) / 16
    noise = np.convolve(noise, kernel, mode="same")
    noise = np.convolve(noise, kernel, mode="same")
    noise *= 0.05
    noise_env = _env(n, sr, start=0.3, attack=2.5, sustain_until=4.0, fade_to=6.0,
                     attack_curve=1.5, fade_curve=1.8)

    # ─── Mix ──────────────────────────────────────────────────────────────
    wave = (
        sub * sub_env
        + octave * octave_env
        + minor3 * minor3_env
        + fifth * fifth_env
        + rise * rise_env
        + high * high_env
        + noise * noise_env
    )

    # Subtle global breathing wobble (~0.35 Hz, ±5% AM)
    wave *= 1.0 - 0.05 * (1 - np.cos(2 * np.pi * 0.35 * t)) / 2

    # Soft limit (avoid clipping)
    peak = np.abs(wave).max()
    if peak > 0.95:
        wave *= 0.95 / peak

    return wave.astype(np.float32)


def play():
    """Play the startup sound. Silently no-ops if audio output is unavailable."""
    try:
        import sounddevice as sd
        sr = 44100
        sd.play(_build(sr), sr)
        sd.wait()
    except Exception as e:
        print(f"  [startup sound skipped: {e}]")


if __name__ == "__main__":
    play()
