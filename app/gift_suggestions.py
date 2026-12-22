"""Gift ideas from Claude. Knows nothing about HTTP.

Only this file knows that Claude is what writes the suggestions. Changing the
model, the prompt or the provider would change this file and nothing else.
"""

from datetime import date

import anthropic

from . import config  # noqa: F401  (loads .env before the client is built)
from .models import Friend

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = (
    "You help someone choose gifts for their friends. "
    "Use only what the notes say about the friend; do not invent facts about them. "
    "Suggest 3 gift ideas. For each, give the idea and one sentence on why it fits. "
    "Reply in plain text, no markdown."
)

# One shared client; it finds credentials by itself (API key or ant sign-in).
client = anthropic.Anthropic()


class ClaudeSignInMissing(Exception):
    """Claude refused the credentials: the sign-in is missing or has expired."""


class SuggestionFailed(Exception):
    """The Claude call failed, or Claude declined the request."""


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
    """Raise `ClaudeSignInMissing` or `SuggestionFailed` when no ideas come back."""
    try:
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
    # AuthenticationError is a kind of APIError, so it is caught first.
    except anthropic.AuthenticationError as error:
        raise ClaudeSignInMissing from error
    except anthropic.APIError as error:
        raise SuggestionFailed(str(error)) from error

    if response.stop_reason == "refusal":
        raise SuggestionFailed("Claude declined this request")
    # content is a list of blocks (thinking, text, ...); keep only the text.
    return "".join(block.text for block in response.content if block.type == "text")
