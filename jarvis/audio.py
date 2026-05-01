"""Local audio I/O for Jarvis — wake word, STT, TTS, recording, barge-in.

Every wake/watchdog loop prints a live status line every ~1.5s with current
amplitude and max wake-word score so you can see whether your mic is reaching
the model in real-time.


All audio runs on the CPU. No cloud calls.

  wake word  : openWakeWord     ("hey jarvis" pre-trained model)
  STT        : faster-whisper   (distil-small.en by default)
  TTS        : Kokoro-82M       (am_michael voice by default)

Streaming TTS:
  `speak_streaming(text_chunks)` takes an iterator of text deltas (e.g. from a
  streaming LLM), splits on sentence boundaries, synthesises each sentence in
  a producer thread, and plays them in order from a queue. Latency-to-first-
  audio is ~one sentence's synthesis time, not the whole response.

Barge-in:
  `start_wake_watchdog()` runs the wake-word detector in a background thread
  while Jarvis is speaking. If "hey jarvis" fires, it calls `sd.stop()` and
  sets the interrupt flag — the playback loop drains its queue and returns,
  letting the main loop pick up the new command immediately.

The model engines are lazy-loaded inside `init()` so import-time is cheap.
First run downloads ~550 MB of model weights to `jarvis/models/`.
"""
from pathlib import Path
import asyncio
import queue
import re
import sys
import threading
import time
import urllib.request

import numpy as np
import sounddevice as sd

import config

# ─── Model file paths (Kokoro is downloaded by us; Whisper + OWW handle their own) ──
MODELS_DIR = Path(__file__).resolve().parent / "models"
KOKORO_MODEL = MODELS_DIR / "kokoro-v1.0.onnx"
KOKORO_VOICES = MODELS_DIR / "voices-v1.0.bin"

KOKORO_MODEL_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"
)
KOKORO_VOICES_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
)

# Engines (filled in by init())
_wake = None
_stt = None
_tts = None
_vad = None  # WebRTC VAD instance for end-of-speech detection

# Barge-in / interrupt state
_interrupt = threading.Event()
_watchdog_stop = threading.Event()
_watchdog_thread: threading.Thread | None = None

# Sentence boundary — only real sentence-end punctuation. Kokoro's create_stream
# handles internal pacing/prosody much better than us pre-splitting on commas.
_SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


# ─── Setup helpers ─────────────────────────────────────────────────────
def _download(url: str, dest: Path) -> None:
    print(f"  [downloading {dest.name} (one-time)...]")

    def hook(blocknum, blocksize, totalsize):
        if totalsize > 0:
            pct = min(100, blocknum * blocksize * 100 // totalsize)
            sys.stdout.write(f"\r    {pct:3d}%")
            sys.stdout.flush()

    urllib.request.urlretrieve(url, dest, reporthook=hook)
    sys.stdout.write("\n")


def _ensure_kokoro_files() -> None:
    MODELS_DIR.mkdir(exist_ok=True)
    if not KOKORO_MODEL.exists():
        _download(KOKORO_MODEL_URL, KOKORO_MODEL)
    if not KOKORO_VOICES.exists():
        _download(KOKORO_VOICES_URL, KOKORO_VOICES)


def init() -> None:
    """Load all three engines into memory. Safe to call repeatedly."""
    global _wake, _stt, _tts

    if _wake is None:
        from openwakeword.model import Model
        from openwakeword.utils import download_models as oww_download
        oww_download()  # one-time fetch of openWakeWord's pre-trained models
        _wake = Model(
            wakeword_models=[config.WAKE_WORD],
            inference_framework="onnx",
        )

    if _stt is None:
        from faster_whisper import WhisperModel
        print(f"  [loading STT: faster-whisper / {config.STT_MODEL}...]")
        _stt = WhisperModel(
            config.STT_MODEL,
            device="cpu",
            compute_type="int8",
        )

    if _tts is None:
        _ensure_kokoro_files()
        from kokoro_onnx import Kokoro
        print(f"  [loading TTS: Kokoro / voice={config.TTS_VOICE}...]")
        _tts = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
        # Pre-warm: first synth pays the cold-start cost. Burn it here, not on the
        # first user-visible response.
        try:
            _tts.create("Online.", voice=config.TTS_VOICE,
                        speed=config.TTS_SPEED, lang=config.TTS_LANG)
        except Exception:
            pass

    global _vad
    if _vad is None:
        try:
            import webrtcvad
            _vad = webrtcvad.Vad(getattr(config, "VAD_AGGRESSIVENESS", 2))
        except ImportError:
            print("  [warn: webrtcvad not installed — falling back to amplitude VAD."
                  " run: pip install webrtcvad-wheels]")
            _vad = None


# ─── Interrupt / barge-in plumbing ─────────────────────────────────────
def clear_interrupt() -> None:
    _interrupt.clear()


def is_interrupted() -> bool:
    return _interrupt.is_set()


def start_wake_watchdog() -> None:
    """Spawn a background thread that listens for the wake word.
    On detection: sets the interrupt event and calls sd.stop().

    Trigger requires BOTH a high wake-word score AND audio amplitude above the
    silence threshold. openWakeWord can spuriously score high on noise/silence
    input; the amplitude gate filters that out."""
    global _watchdog_thread
    if _wake is None:
        init()
    _interrupt.clear()
    _watchdog_stop.clear()

    def watch():
        chunk = 1280  # 80 ms at 16 kHz
        window_n = 13  # ~1.04 s of history
        recent: list[float] = []
        try:
            with sd.InputStream(samplerate=16000, channels=1, dtype="int16") as stream:
                while not _watchdog_stop.is_set():
                    data, _ = stream.read(chunk)
                    if _watchdog_stop.is_set():
                        break
                    amp = float(np.abs(data).mean())
                    recent.append(amp)
                    if len(recent) > window_n:
                        recent.pop(0)
                    scores = _wake.predict(data[:, 0])
                    score = scores.get(config.WAKE_WORD, 0.0)
                    if score > config.WAKE_THRESHOLD and max(recent) > config.SILENCE_THRESHOLD:
                        print(f"  [watchdog: wake fired (score={score:.2f}, recent-peak={int(max(recent))})]")
                        _interrupt.set()
                        sd.stop()
                        return
        except Exception as e:
            print(f"  [watchdog: {e}]")

    _watchdog_thread = threading.Thread(target=watch, daemon=True)
    _watchdog_thread.start()


def stop_wake_watchdog() -> None:
    """Tell the watchdog to exit and wait briefly for it to release the mic."""
    _watchdog_stop.set()
    if _watchdog_thread is not None:
        _watchdog_thread.join(timeout=0.5)


# ─── Public audio API ──────────────────────────────────────────────────
def listen_for_wake() -> None:
    """Block until the wake word fires.

    Trigger requires: score > WAKE_THRESHOLD AND any chunk in the last ~1s had
    amplitude > SILENCE_THRESHOLD. The sliding-window amplitude gate filters
    out openWakeWord's spurious high scores on silence/noise without blocking
    real wake-words whose score peaks on the (often quieter) trailing syllable.

    Prints a status line every ~1.5s with current amplitude + max recent score."""
    if _wake is None:
        init()
    chunk = 1280   # 80 ms at 16 kHz
    window_n = 13  # ~1.04 s of history
    recent_amp: list[float] = []
    recent_score: list[float] = []
    last_report = time.time()
    with sd.InputStream(samplerate=16000, channels=1, dtype="int16") as stream:
        while True:
            data, _ = stream.read(chunk)
            amp = float(np.abs(data).mean())
            recent_amp.append(amp)
            if len(recent_amp) > window_n:
                recent_amp.pop(0)
            scores = _wake.predict(data[:, 0])
            score = scores.get(config.WAKE_WORD, 0.0)
            recent_score.append(score)
            if len(recent_score) > window_n:
                recent_score.pop(0)

            # Only print when something interesting is happening — not pure silence.
            # "Interesting" = amplitude crossed silence threshold, or score is non-trivial.
            now = time.time()
            interesting = max(recent_amp) > config.SILENCE_THRESHOLD or max(recent_score) > 0.1
            if interesting and now - last_report >= 1.5:
                print(f"  [listening: amp peak={int(max(recent_amp))} | wake-score max={max(recent_score):.2f}]")
                last_report = now

            if score > config.WAKE_THRESHOLD and max(recent_amp) > config.SILENCE_THRESHOLD:
                print(f"  [wake! score={score:.2f}, recent peak amp={int(max(recent_amp))}]")
                # Clear the model's internal buffer — otherwise it stays "primed"
                # by the wake-word audio and won't fire again for several seconds.
                try:
                    _wake.reset()
                except Exception:
                    pass
                return


def _record_phase(stream) -> np.ndarray | None:
    """Read from an already-open InputStream until end-of-speech is detected
    (via WebRTC VAD when available, falling back to amplitude threshold).
    Returns int16 mono samples or None if no real speech captured."""
    use_vad = _vad is not None
    # 20ms chunks for VAD (it requires 10/20/30ms at 16 kHz). 100ms for amp fallback.
    chunk_samples = 320 if use_vad else 1600
    chunk_s = chunk_samples / config.SAMPLE_RATE

    silence_max = int(getattr(config, "VAD_SILENCE_MS", 400) / (chunk_s * 1000))
    initial_max = int(getattr(config, "INITIAL_WAIT_SECONDS", 5.0) / chunk_s)
    min_speech = int(getattr(config, "VAD_MIN_SPEECH_MS", 250) / (chunk_s * 1000))

    frames: list = []
    silence_count = 0
    initial_silent = 0
    speech_count = 0
    peak = 0.0
    last_report = time.time()
    timed_out = False

    print("  [recording — speak now]")
    while True:
        data, _ = stream.read(chunk_samples)
        frames.append(data.copy())
        amp = float(np.abs(data).mean())
        peak = max(peak, amp)

        if use_vad:
            try:
                is_speech = _vad.is_speech(data[:, 0].tobytes(), config.SAMPLE_RATE)
            except Exception:
                is_speech = amp > config.SILENCE_THRESHOLD
        else:
            is_speech = amp > config.SILENCE_THRESHOLD

        if is_speech:
            silence_count = 0
            speech_count += 1
        else:
            silence_count += 1
            if speech_count == 0:
                initial_silent += 1

        now = time.time()
        if speech_count > 0 and now - last_report >= 1.5:
            print(f"  [speaking: peak={int(peak)} silence-streak={silence_count} speech-frames={speech_count}]")
            last_report = now

        if speech_count > 0 and silence_count >= silence_max:
            break
        if speech_count == 0 and initial_silent >= initial_max:
            timed_out = True
            break
        if len(frames) * chunk_s > config.MAX_RECORDING_SECONDS:
            break

    backend = "vad" if use_vad else "amp"
    print(f"  [mic peak: {int(peak)}, {backend} speech-frames: {speech_count}/{min_speech}"
          f"{', timed out waiting' if timed_out else ''}]")

    if speech_count < min_speech:
        return None
    return np.concatenate(frames)[:, 0]


def listen_then_record() -> np.ndarray | None:
    """Wait for the wake word, then immediately continue recording the user's
    command — all on a single open InputStream so there's no audio dead-zone
    between wake firing and recording starting. Returns int16 mono samples at
    16 kHz, or None if no real speech was captured."""
    if _wake is None:
        init()

    wake_chunk = 1280   # 80 ms at 16 kHz — what openWakeWord requires
    window_n = 13       # ~1.04 s amplitude history for wake-gate

    recent_amp: list[float] = []
    recent_score: list[float] = []
    last_report = time.time()

    with sd.InputStream(samplerate=16000, channels=1, dtype="int16") as stream:
        # ── Phase 1 — wait for wake word ───────────────────────────────
        while True:
            data, _ = stream.read(wake_chunk)
            amp = float(np.abs(data).mean())
            recent_amp.append(amp)
            if len(recent_amp) > window_n:
                recent_amp.pop(0)
            scores = _wake.predict(data[:, 0])
            score = scores.get(config.WAKE_WORD, 0.0)
            recent_score.append(score)
            if len(recent_score) > window_n:
                recent_score.pop(0)

            now = time.time()
            interesting = max(recent_amp) > config.SILENCE_THRESHOLD or max(recent_score) > 0.1
            if interesting and now - last_report >= 1.5:
                print(f"  [listening: amp peak={int(max(recent_amp))} | wake-score max={max(recent_score):.2f}]")
                last_report = now

            if score > config.WAKE_THRESHOLD and max(recent_amp) > config.SILENCE_THRESHOLD:
                print(f"  [wake! score={score:.2f}, recent peak amp={int(max(recent_amp))}]")
                try:
                    _wake.reset()
                except Exception:
                    pass
                break

        # Audible cue (separate output stream — runs alongside our InputStream).
        beep()

        # ── Phase 2 — VAD-driven recording on the SAME open stream ────
        return _record_phase(stream)


def record_until_silence() -> np.ndarray | None:
    """Open a fresh mic stream and record using VAD endpointing. Used after
    a barge-in interrupt where there's no wake-word phase — just record."""
    if _vad is None:
        init()
    with sd.InputStream(samplerate=config.SAMPLE_RATE, channels=1, dtype="int16") as stream:
        return _record_phase(stream)


def transcribe(audio_int16: np.ndarray) -> str:
    """Transcribe int16 mono 16 kHz audio to text. Uses faster-whisper's VAD
    filter to strip internal silence, which speeds up CPU transcription and
    eliminates trailing-silence hallucinations.

    Logs the average log-probability — values below ~-1.0 indicate the model
    was uncertain, often a sign the audio was misheard."""
    if _stt is None:
        init()
    audio_float = audio_int16.astype(np.float32) / 32768.0
    segments, _ = _stt.transcribe(
        audio_float,
        beam_size=config.STT_BEAM_SIZE,
        language="en",
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 200},
        condition_on_previous_text=False,
    )
    seg_list = list(segments)
    text = "".join(s.text for s in seg_list).strip()
    if seg_list:
        avg_logprob = sum(s.avg_logprob for s in seg_list) / len(seg_list)
        no_speech = sum(s.no_speech_prob for s in seg_list) / len(seg_list)
        print(f"  [stt: avg_logprob={avg_logprob:.2f}, no_speech_prob={no_speech:.2f}]")
    return text


def _stream_synth_to_queue(sentence: str, audio_q: queue.Queue) -> None:
    """Synthesise `sentence` via Kokoro's streaming API and push each audio
    chunk into `audio_q` as it arrives. Falls back to a single create() call
    if streaming is unavailable. Bridges Kokoro's async generator to our sync
    pipeline by running the consumer in a fresh event loop."""
    sentence = sentence.strip()
    if not sentence:
        return

    async def _consume():
        try:
            async for samples, sr in _tts.create_stream(
                sentence,
                voice=config.TTS_VOICE,
                speed=config.TTS_SPEED,
                lang=config.TTS_LANG,
            ):
                if _interrupt.is_set():
                    return
                audio_q.put((samples, sr))
        except AttributeError:
            # Older kokoro-onnx without create_stream — fall back to one-shot.
            samples, sr = _tts.create(
                sentence,
                voice=config.TTS_VOICE,
                speed=config.TTS_SPEED,
                lang=config.TTS_LANG,
            )
            audio_q.put((samples, sr))
        except Exception as e:
            print(f"  [TTS: {e}]")

    try:
        asyncio.run(_consume())
    except Exception as e:
        print(f"  [TTS-stream: {e}]")


def speak_streaming(text_chunks) -> None:
    """Stream synthesis + playback. `text_chunks` is any iterable of strings
    (e.g. an LLM token stream). Splits on sentence boundaries; each sentence
    is streamed through Kokoro's create_stream so audio plays as soon as the
    first chunk is ready, before the full sentence finishes synthesising."""
    if _tts is None:
        init()

    audio_q: queue.Queue = queue.Queue()
    SENTINEL = None

    def producer():
        buffer = ""
        try:
            for chunk in text_chunks:
                if _interrupt.is_set():
                    break
                buffer += chunk
                while True:
                    m = _SENTENCE_END.search(buffer)
                    if not m:
                        break
                    end = m.end()
                    sentence = buffer[:end]
                    buffer = buffer[end:]
                    _stream_synth_to_queue(sentence, audio_q)
                    if _interrupt.is_set():
                        break
            # Flush any tail that never hit a sentence boundary
            if buffer.strip() and not _interrupt.is_set():
                _stream_synth_to_queue(buffer, audio_q)
        finally:
            audio_q.put(SENTINEL)

    prod_thread = threading.Thread(target=producer, daemon=True)
    prod_thread.start()

    while True:
        item = audio_q.get()
        if item is SENTINEL:
            break
        if _interrupt.is_set():
            continue  # drain whatever the producer already queued
        samples, sr = item
        sd.play(samples, sr)
        sd.wait()
        if _interrupt.is_set():
            sd.stop()

    prod_thread.join(timeout=0.5)


def speak(text: str) -> None:
    """Speak a single string. Wrapper around speak_streaming for one-shot use."""
    if text:
        speak_streaming(iter([text]))


def beep(freq: float = 880.0, duration: float = 0.08) -> None:
    """Short acknowledgement tone after the wake word fires."""
    sr = 16000
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    tone = (0.25 * np.sin(2 * np.pi * freq * t)).astype(np.float32)
    fade = max(1, int(0.005 * sr))
    tone[:fade] *= np.linspace(0, 1, fade)
    tone[-fade:] *= np.linspace(1, 0, fade)
    sd.play(tone, sr)
    sd.wait()
