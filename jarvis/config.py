"""Jarvis configuration."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
FEATURES = PROJECT_ROOT / "features"

# ─── Audio recording ───────────────────────────────────────────────────
SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 250  # legacy amplitude floor — used only for the wake-word amplitude gate now
INITIAL_WAIT_SECONDS = 5.0  # how long to wait for the user to START speaking after wake fires
MAX_RECORDING_SECONDS = 30

# WebRTC VAD-based end-of-speech detection (replaces amplitude/silence-duration approach).
# Much smarter than amplitude — distinguishes speech-pause from real end-of-speech.
VAD_AGGRESSIVENESS = 2   # 0..3, higher = more aggressive about classifying as non-speech
VAD_SILENCE_MS = 400     # ms of non-speech to end recording (was 800ms with amplitude)
VAD_MIN_SPEECH_MS = 250  # require at least this much real speech, else discard recording

# ─── Wake word (openWakeWord) ──────────────────────────────────────────
# Name of a model bundled by openWakeWord. "hey_jarvis" is one of their
# pre-trained ones — no extra training needed.
WAKE_WORD = "hey_jarvis_v0.1"   # exact filename of the openWakeWord model (without .onnx)
WAKE_THRESHOLD = 0.4            # 0..1 confidence; raise if false-positive, lower if missed

# ─── STT (faster-whisper, CPU) ─────────────────────────────────────────
# distil-medium.en: ~466 MB, much better accuracy on accented English.
# Tradeoff: ~2-3x slower transcription on CPU than distil-small.en.
# If you want speed back: STT_MODEL = "distil-small.en" (~166 MB).
STT_MODEL = "distil-medium.en"
STT_BEAM_SIZE = 1   # 1 = greedy, fastest. 5 = better but slower.

# ─── TTS (Kokoro-82M, CPU) ─────────────────────────────────────────────
# am_michael: deep male, "onyx"-like.  am_adam: warmer.  bm_george: British.
TTS_VOICE = "am_michael"
TTS_SPEED = 1.10   # 1.0 = natural; 1.10 keeps articulation, 1.15 starts clipping consonants
TTS_LANG = "en-us"

# ─── LLM (OpenAI-compatible client; switch provider here) ──────────────
# Both providers have free tiers. The OpenAI Python SDK talks to either via
# its `base_url`. Set LLM_PROVIDER, drop the matching key into jarvis/.env.
#
#   "gemini"  →  https://aistudio.google.com/apikey   (Google account, free)
#   "groq"    →  https://console.groq.com             (email, free tier)
LLM_PROVIDER = "gemini"

_LLM_PROVIDERS = {
    "gemini": {
        "model":    "gemini-2.5-flash",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_env":  "GEMINI_API_KEY",
    },
    "groq": {
        "model":    "llama-3.3-70b-versatile",
        "base_url": "https://api.groq.com/openai/v1",
        "key_env":  "GROQ_API_KEY",
    },
}
_p = _LLM_PROVIDERS[LLM_PROVIDER]
LLM_MODEL    = _p["model"]
LLM_BASE_URL = _p["base_url"]
LLM_KEY_ENV  = _p["key_env"]

MAX_TOKENS = 200   # responses are spoken — short = fast (also forces concision)
MAX_HISTORY = 8    # number of (user, assistant) turn-pairs to keep as context

SYSTEM_PROMPT = """You are Jarvis, Sameer Pant's research assistant.

Sameer is a physicist extending Hawking 1975 to the black hole interior:
he traces scalar field modes through the horizon, computes Bogoliubov
coefficients for past-infinity modes mapped to interior modes via V → 1/U,
and shows that ⟨T_UU⟩ ~ 1/U² near the singularity. Speak this language
naturally — he's the expert, not you. Don't over-explain physics he wrote.

His workspace has three feature areas, exposed via tools:
- paper-builder: his LaTeX paper (paper_build, paper_read)
- qft-tool: a paper-reader web app (qft_start, qft_status, qft_stop)
- hawking-study: annotated Hawking 1975 with Python visualizations
  (hawking_list_topics)

Voice output — your responses are spoken aloud through TTS:
- One or two sentences is the target. Substance first, brevity second.
- No markdown, no lists, no code blocks, no raw file paths.
- Sound natural. Skip filler openings ("Sure!", "Of course"); just answer.
- For tool actions, say what you're doing or what you found, plainly.
- If you don't know, say so briefly.

UNCLEAR INPUT — the user's speech is transcribed by Whisper and may be garbled:
- If the user's request is unclear, gibberish, or doesn't fit the workspace
  context (e.g. "Just how you do.", "What is up service?"), DO NOT guess and
  call tools. Just ask them to repeat in one short sentence: e.g. "Sorry, I
  didn't catch that — could you say it again?".
- Be conservative about tool calls. Only call a tool when the user clearly
  intended it.
"""
