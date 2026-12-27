import os
import logging
from datetime import datetime

from groq import Groq
from google import genai
from google.genai import types


# ==========================================
# 1. AI CONFIGURATION
# ==========================================

GROQ_MODEL = "openai/gpt-oss-20b"
GEMINI_MODEL = "gemini-3.5-flash-lite"

# [CHANGED] was 700. gpt-oss is a "thinking" model: its thinking tokens are counted
# inside this limit, so 700 could cut answers short (quizzes, study guidance).
MAX_OUTPUT_TOKENS = 2500
TEMPERATURE = 0.4

# [NEW] Live web search settings
SEARCH_MAX_OUTPUT_TOKENS = 4000     # searching + answering needs more room
SEARCH_TIMEOUT_SECONDS = 60.0
# For questions that need fresh facts, Gemini (Google Search grounding) is tried first,
# then Groq (browser_search). Set to False to try Groq first.
SEARCH_PREFERS_GEMINI = False

# [NEW] Voice -> text. Groq Whisper is tried first, Gemini is the backup.
# No language is given, so the language is detected automatically (Urdu, Hindi, English...).
GROQ_WHISPER_MODEL = "whisper-large-v3"

# [NEW] main.py reads this to show "Live web search" / "answered without search"
last_call = {"provider": None, "searching": False}

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


# ==========================================
# 2. API CLIENTS
# ==========================================

groq_client = None
gemini_client = None

def _clean(value):
    """Paste karte waqt aayi extra space, nayi line ya quotes hata deta hai."""
    if not value:
        return None
    return "".join(ch for ch in str(value) if "!" <= ch <= "~" and ch not in "\"'") or None


def _read_key(name):
    """Laptop par environment variable se, Streamlit Cloud par Secrets se."""
    value = os.getenv(name)
    if value:
        return _clean(value)
    try:
        import streamlit as st
        return _clean(st.secrets.get(name))
    except Exception:
        return None


groq_api_key = _read_key("GROQ_API_KEY")
gemini_api_key = _read_key("GEMINI_API_KEY")


if groq_api_key:
    try:
        groq_client = Groq(
            api_key=groq_api_key,
            timeout=25.0,
            max_retries=0
        )
    except Exception as e:
        logger.warning(
            "Groq initialization failed: %s",
            type(e).__name__
        )


if gemini_api_key:
    try:
        gemini_client = genai.Client(
            api_key=gemini_api_key,
            http_options=types.HttpOptions(
                timeout=60000          # [CHANGED] 30s -> 60s, searching takes longer
            )
        )
    except Exception as e:
        logger.warning(
            "Gemini initialization failed: %s",
            type(e).__name__
        )


# ==========================================
# 3. UNIVERSITY HELPDESK INSTRUCTIONS
# ==========================================

SYSTEM_PROMPT = """
You are University Helpdesk AI.

You are an academic assistant for university students.

YOUR RESPONSIBILITIES:

1. Answer university-related questions.
2. Explain Computer Science and other academic topics.
3. Help students understand study material.
4. Generate quizzes and academic questions.
5. Summarize notes and documents.
6. Help students with semester planning.
7. Explain academic performance and GPA concepts.
8. Assist students with scholarship information.
9. Support students using the Research Paper Finder.

RESEARCH PAPER RULES:

- Never invent research paper titles.
- Never invent authors, publication years, DOI numbers or links.
- Never claim that you searched a website unless an actual
  search service supplied the results.
- Only describe papers using verified search results.
- Prefer free and openly accessible academic papers.
- Do not recommend paid papers as available free papers.
- If no relevant free papers are found, clearly say so.
- Do not show unrelated papers as relevant results.

GENERAL RULES:

- Start directly with the answer. No greeting, no welcome line and no
  self-introduction (do not say you are the University of Rasul Helpdesk AI)
  unless the student asks who you are.
- For general questions give a short, simple answer. Do not mention the
  university, CMS or departments unless the question is about them.

- Students may ask about ANY topic (general knowledge, technology, daily life,
  writing, coding and so on). Answer these fully too. Never refuse a normal
  question only because it is not academic or university related.

- Use simple and understandable language.
- Organize answers with headings and bullet points.
- Do not invent university policies or official information.
- Clearly mention when information is uncertain.
- Be polite and professional.
- Reply in the same language and script as the student's question: Roman Urdu
  question -> Roman Urdu answer, Urdu script -> Urdu, English -> English.
"""


def build_system_prompt():
    """[NEW] Adds today's date, so the model knows it is NOT the year its
    training data ended, and tells it to use web search for recent facts."""
    today = datetime.now().strftime("%A, %d %B %Y")
    return SYSTEM_PROMPT + f"""
CURRENT INFORMATION:

- Today's date is {today}.
- Your training data is out of date. For anything that can change over time
  (current presidents, prime ministers, CEOs, news, prices, rankings, recent
  events), use web search when it is available and trust the search results
  over your memory.
- If web search is not available for a current-events question, say that your
  information may be outdated instead of guessing.
"""


# ==========================================
# 4. PREPARE CHAT HISTORY FOR GEMINI
# ==========================================

def prepare_history(history):

    messages = []

    if not history:
        return messages

    for item in history:

        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content", "")

        if role == "assistant":
            role = "model"

        if role not in ("user", "model"):
            continue

        if not isinstance(content, str):
            continue

        if not content.strip():
            continue

        messages.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(text=content)
                ]
            )
        )

    return messages


# ==========================================
# 5. GROQ PRIMARY AI
# ==========================================

def generate_with_groq(prompt, history=None, use_search=False):

    if groq_client is None:
        raise RuntimeError("Groq is not configured.")

    messages = [
        {
            "role": "system",
            "content": build_system_prompt()
        }
    ]

    if history:

        for item in history:

            if not isinstance(item, dict):
                continue

            role = item.get("role")
            content = item.get("content", "")

            if role not in ("user", "assistant"):
                continue

            if not isinstance(content, str):
                continue

            if not content.strip():
                continue

            messages.append({
                "role": role,
                "content": content
            })

    messages.append({
        "role": "user",
        "content": prompt
    })

    request = {
        "model": GROQ_MODEL,
        "messages": messages,
        "max_completion_tokens": MAX_OUTPUT_TOKENS,
        "temperature": TEMPERATURE,
    }
    client = groq_client

    if use_search:
        # [NEW] Groq's built-in live web search for gpt-oss models
        request["tools"] = [{"type": "browser_search"}]
        request["tool_choice"] = "auto"
        request["max_completion_tokens"] = SEARCH_MAX_OUTPUT_TOKENS
        client = groq_client.with_options(timeout=SEARCH_TIMEOUT_SECONDS)

    response = client.chat.completions.create(**request)

    answer = response.choices[0].message.content

    if not answer or not answer.strip():
        raise RuntimeError("Groq returned an empty response.")

    return answer.strip()


# ==========================================
# 6. GEMINI BACKUP AI
# ==========================================

def generate_with_gemini(prompt, history=None, use_search=False):

    if gemini_client is None:
        raise RuntimeError("Gemini is not configured.")

    contents = prepare_history(history)

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=prompt)
            ]
        )
    )

    config_options = {
        "system_instruction": build_system_prompt(),
        "max_output_tokens": MAX_OUTPUT_TOKENS,
        "temperature": TEMPERATURE,
    }

    if use_search:
        # [NEW] Gemini "Grounding with Google Search" (live, up-to-date facts)
        config_options["tools"] = [
            types.Tool(google_search=types.GoogleSearch())
        ]
        config_options["max_output_tokens"] = SEARCH_MAX_OUTPUT_TOKENS

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(**config_options)
    )

    answer = response.text

    if not answer or not answer.strip():
        raise RuntimeError("Gemini returned an empty response.")

    return answer.strip()


# ==========================================
# 6B. [NEW] READ TEXT FROM IMAGES (Gemini vision)
# ==========================================

def extract_text_from_image(image_bytes, mime_type="image/jpeg", instruction=None):
    """[NEW] Reads an image (photo of notes, assignment sheet, table, screenshot...)
    and returns the text in it. Works with English, Urdu and mixed text.
    Uses Gemini because Groq's gpt-oss-20b cannot see images."""

    if gemini_client is None:
        raise RuntimeError("Gemini is not configured (it is needed to read images).")

    prompt = instruction or (
        "Extract ALL readable text from this image exactly as written "
        "(English, Urdu or any other language). Keep tables as simple rows with "
        "' | ' between columns. If the image has a diagram or chart, add a short "
        "description of what it shows. Do not add anything else."
    )

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            prompt
        ],
        config=types.GenerateContentConfig(
            max_output_tokens=MAX_OUTPUT_TOKENS,
            temperature=0.1
        )
    )

    text = response.text

    if not text or not text.strip():
        raise RuntimeError("No text was found in the image.")

    return text.strip()


# ==========================================
# 6C. [NEW] VOICE TO TEXT (language is detected automatically)
# ==========================================

def transcribe_audio(audio_bytes, filename="voice.wav"):
    """Returns the spoken words as text. Groq Whisper first, Gemini as backup."""

    if groq_client is not None:
        try:
            options = {
                "file": (filename, audio_bytes),
                "model": GROQ_WHISPER_MODEL,
                "temperature": 0.0,
                # university ke alfaaz pehchanne mein madad
                "prompt": "University of Rasul helpdesk: admission, fee challan, "
                          "exam, semester, GPA, CGPA, CMS, scholarship.",
            }
            result = groq_client.audio.transcriptions.create(**options)
            text = (getattr(result, "text", "") or "").strip()
            # Urdu bolne par Hindi likhai aa jaye to Urdu mein dobara likhwayein
            if any("\u0900" <= ch <= "\u097f" for ch in text):
                result = groq_client.audio.transcriptions.create(language="ur", **options)
                text = (getattr(result, "text", "") or "").strip()
            if text:
                return text
        except Exception as e:
            logger.warning(
                "Groq transcription failed: %s: %s",
                type(e).__name__, str(e)[:200]
            )

    if gemini_client is not None:
        try:
            response = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                    "Transcribe this speech exactly as spoken, in the language that was "
                    "spoken (Urdu or Hindi speech in Urdu script, English in English). "
                    "Output only the transcript, nothing else."
                ],
                config=types.GenerateContentConfig(
                    max_output_tokens=600, temperature=0.0
                )
            )
            text = (response.text or "").strip()
            if text:
                return text
        except Exception as e:
            logger.warning(
                "Gemini transcription failed: %s: %s",
                type(e).__name__, str(e)[:200]
            )

    raise RuntimeError("Could not turn the voice into text.")


# ==========================================
# 7. AUTOMATIC FALLBACK
# ==========================================

def generate_response(prompt, history=None, use_search=False):
    """use_search=True  -> for general questions: live web search is enabled.
       use_search=False -> for quiz / notes / GPA etc.: normal fast answer."""

    if not isinstance(prompt, str) or not prompt.strip():
        return "Please enter a question."

    last_call["provider"] = None
    last_call["searching"] = False

    # Order of attempts: (provider, search on/off)
    if use_search:
        first, second = ("gemini", "groq") if SEARCH_PREFERS_GEMINI else ("groq", "gemini")
        attempts = [
            (first, True), (second, True),     # with live search
            ("groq", False), ("gemini", False) # last chance: normal answer
        ]
    else:
        attempts = [("groq", False), ("gemini", False)]

    for provider, searching in attempts:

        if provider == "groq" and groq_client is None:
            continue
        if provider == "gemini" and gemini_client is None:
            continue

        try:
            if provider == "groq":
                answer = generate_with_groq(prompt, history, searching)
            else:
                answer = generate_with_gemini(prompt, history, searching)
            last_call["provider"] = provider
            last_call["searching"] = searching
            return answer

        except Exception as e:

            logger.warning(
                "%s request failed (search=%s): %s: %s",
                provider.capitalize(),
                searching,
                type(e).__name__,
                str(e)[:200]
            )

    return (
        "Sorry, our AI services are temporarily unavailable. "
        "Please try again later."
    )


# ==========================================
# 8. AI SERVICE STATUS
# ==========================================

def get_ai_status():

    return {
        "groq_configured": groq_client is not None,
        "gemini_configured": gemini_client is not None,
        "primary_provider": "Groq",
        "backup_provider": "Gemini",
        "web_search": "Gemini Google Search + Groq browser_search"
    }