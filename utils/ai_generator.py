"""
Uses Groq (free, fast open-model inference) to turn
(topic + competitor keyword signal + optional transcript) into
ready-to-paste YouTube titles, tags, and an SEO description.

Groq's API is OpenAI-compatible, so we use its chat.completions
endpoint with JSON mode so the Streamlit UI can render the result
directly into copy-paste boxes.
"""

import json
from groq import Groq


SYSTEM_PROMPT = """You are TagGenie, an expert YouTube SEO strategist.
Given a video topic, optional transcript excerpt, and real keyword signal
pulled from top-performing competitor videos, generate scroll-stopping,
click-worthy, and SEO-optimized YouTube metadata.

Rules:
- Titles: under 60 characters where possible, no clickbait that misleads,
  written to match what people actually search for.
- Tags: mix of broad and specific/long-tail tags, no duplicates, no hashtags.
- Description: 2-3 short paragraphs, first sentence must hook + include the
  primary keyword naturally, include a soft call-to-action at the end.
- Ground your suggestions in the provided keyword signal when it's relevant;
  don't ignore it.
- Respond with STRICT JSON only. No markdown, no commentary, no code fences.

JSON shape:
{
  "titles": ["...", "...", "...", "...", "..."],
  "tags": ["...", "..."],
  "description": "...",
  "reasoning": "one short sentence on the SEO strategy used"
}
"""


def build_user_prompt(topic: str, transcript: str, keyword_signal: dict) -> str:
    parts = [f"VIDEO TOPIC / DRAFT TITLE:\n{topic}\n"]

    if transcript:
        parts.append(f"TRANSCRIPT EXCERPT:\n{transcript}\n")

    if keyword_signal:
        parts.append(
            "COMPETITOR KEYWORD SIGNAL (from top-ranking videos on this topic):\n"
            f"- Frequently reused tags: {', '.join(keyword_signal.get('top_tags', [])[:15])}\n"
            f"- Frequent words in top titles: {', '.join(keyword_signal.get('top_title_words', [])[:15])}\n"
            f"- Sample top-performing titles: {' | '.join(keyword_signal.get('sample_titles', [])[:5])}\n"
        )

    parts.append("Generate 5 title options, 15-20 tags, and one description. Respond with JSON only.")
    return "\n".join(parts)


def generate_seo_package(api_key: str, topic: str, transcript: str = "",
                          keyword_signal: dict = None, model: str = "llama-3.3-70b-versatile") -> dict:
    """Calls Groq and returns a parsed dict with titles/tags/description."""
    client = Groq(api_key=api_key)

    user_prompt = build_user_prompt(topic, transcript, keyword_signal or {})

    response = client.chat.completions.create(
        model=model,
        max_tokens=1500,
        temperature=0.7,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    raw_text = response.choices[0].message.content.strip()

    # Defensive cleanup in case the model wraps output in code fences anyway
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Groq did not return valid JSON: {e}\nRaw output: {raw_text}")
