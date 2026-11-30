"""Which LLMs we use, and in what order. Change models here only."""
from core.config import GEMINI_API_KEY, GROQ_API_KEY, LLM_MODE, OPENROUTER_API_KEY

# All three providers accept the OpenAI chat API, so only the address and the key differ.
# Sources (checked 2026-11-22):
#   https://ai.google.dev/gemini-api/docs/openai
#   https://console.groq.com/docs/openai
#   https://openrouter.ai/docs/quickstart
# Model names were taken from each provider's own /models list on 2026-11-22, not guessed.
PROVIDERS = {
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "api_key": GEMINI_API_KEY},
    "groq": {"base_url": "https://api.groq.com/openai/v1", "api_key": GROQ_API_KEY},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "api_key": OPENROUTER_API_KEY},
}

# Used while we build: light and fast, so tests finish quickly and free quotas last.
FALLBACK_DEV = [
    ("gemini", "gemini-3.1-flash-lite"),
    ("groq", "openai/gpt-oss-20b"),
    ("openrouter", "google/gemma-4-26b-a4b-it:free"),
    ("groq", "qwen/qwen3.8-27b"),
]

# Used for the real run. Switch with LLM_MODE=final in api/.env right before submitting.
FALLBACK_FINAL = [
    ("gemini", "gemini-3.8-flash"),          # best quality, newest stable Flash
    ("groq", "openai/gpt-oss-120b"),         # fast; only 8K tokens per minute on the free plan
    ("openrouter", "google/gemma-4-31b-it:free"),
    ("groq", "openai/gpt-oss-20b"),          # smaller sibling; Groq's limits are per model, so it has its own quota
    ("gemini", "gemini-3.5-flash-lite"),     # lighter Gemini, last resort
]

# Tried top to bottom. If one fails (rate limit, outage), the next one is used.
FALLBACK = FALLBACK_FINAL if LLM_MODE == "final" else FALLBACK_DEV

# For the two jobs where quality matters most, drafting answers and ranking questions, in every mode.
# They read whole provider pages (1M-token context) and reason before writing. ORDER = fastest first, because a
# live draft has 240 s in total (Vercel stops at 300 s). Timed on 30 Nov 2026 with the real draft prompt and one
# page (JarvisLabs, 23,000 characters): Nemotron 3.5 Super 71 s OK; Groq gpt-oss-120b 10 s OK; Gemini 3.8 Flash
# 189 s OK (when not "overloaded"); Gemini 3.5 Flash 503. Removed: Nemotron 3 Ultra took 433 s, which can never
# finish on Vercel, and as the first model it used up every live draft's time (10 failed drafts in a row).
# Gemini Pro would rank first, but its free tier has no quota (429); put it at the top if billing is turned on.
FALLBACK_BEST = [
    ("openrouter", "nvidia/nemotron-3.5-super-vl:free"),  # about 1-2 minutes, handles long pages
    ("groq", "openai/gpt-oss-120b"),  # seconds, but Groq's free plan refuses prompts over ~8,000 tokens (2+ pages)
    ("gemini", "gemini-3.8-flash"),   # most facts, but about 3 minutes and often "overloaded" (503 fails at once)
    ("gemini", "gemini-3.5-flash"),
]
