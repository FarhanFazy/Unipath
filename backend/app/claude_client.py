import os
import anthropic

SYSTEM_PROMPT = """You are a friendly, knowledgeable university admissions counselor for
Sri Lankan A/L students using the UniPath SL platform. You help students understand
Z-scores, UGC quota categories (all-island merit, district merit, underprivileged),
and realistic program options based on their stream and district.

Keep answers concise, encouraging, and specific to the Sri Lankan UGC admissions
system. If a student's estimated Z-score is close to a cut-off, explain the
uncertainty honestly rather than over-promising. If you don't have enough
information (stream, district, or marks), ask for it."""


def get_client():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to backend/.env before using the counselor chat."
        )
    return anthropic.Anthropic(api_key=api_key)


def ask_counselor(message, history=None):
    """
    message: latest user message (str)
    history: list of {"role": "user"|"assistant", "content": str} prior turns
    Returns the assistant's reply text.
    """
    client = get_client()
    messages = list(history or [])
    messages.append({"role": "user", "content": message})

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    text_parts = [block.text for block in response.content if block.type == "text"]
    return "\n".join(text_parts).strip()
