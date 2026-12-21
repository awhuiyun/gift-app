from datetime import date

import anthropic
from dotenv import load_dotenv

from .models import Friend

# Read .env into os.environ (FastAPI does not do this on its own).
load_dotenv()

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = (
    "You help someone choose gifts for their friends. "
    "Use only what the notes say about the friend; do not invent facts about them. "
    "Suggest 3 gift ideas. For each, give the idea and one sentence on why it fits. "
    "Reply in plain text, no markdown."
)

# One shared client; it finds credentials by itself (API key or ant sign-in).
client = anthropic.Anthropic()


def build_prompt(friend: Friend) -> str:
    notes = "\n".join(f"- {note.text}" for note in friend.notes) or "(no notes yet)"
    occasions = (
        "\n".join(f"- {o.name} on {o.date.isoformat()}" for o in friend.occasions)
        or "(none recorded)"
    )
    return (
        f"Today is {date.today().isoformat()}.\n\n"
        f"Friend: {friend.name}\n\n"
        f"Notes about them:\n{notes}\n\n"
        f"Upcoming occasions:\n{occasions}"
    )


def suggest_gifts(friend: Friend) -> str:
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_prompt(friend)}],
        output_config={"effort": "medium"},
        # If the model declines a request, retry it once on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined this request")
    # content is a list of blocks (thinking, text, ...); keep only the text.
    return "".join(block.text for block in response.content if block.type == "text")
