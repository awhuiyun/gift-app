"""Gift ideas from Claude. Knows nothing about HTTP.

Only this file knows that Claude is what writes the suggestions. Changing the
model, the prompt or the provider would change this file and nothing else.
"""

import anthropic

from sqlmodel import SQLModel
from pydantic import ValidationError

from . import config  # noqa: F401  (loads .env before the client is built)
from .models import Friend
from .schemas import GiftIdea

MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """You help someone pick thoughtful gifts for their friends.
You get the notes they have jotted down about one friend over time.
Suggest gifts that clearly connect to something in those notes, and say which note
each idea comes from. Stay within the budget, in Singapore dollars.
Prefer things that can be bought or booked in Singapore."""

class GiftIdeas(SQLModel):
    """The shape Claude must answer in"""
    ideas: list[GiftIdea]

# One shared client; it finds credentials by itself (API key or ant sign-in).
client = anthropic.Anthropic()

class ClaudeSignInMissing(Exception):
    """Claude refused the credentials: the sign-in is missing or has expired."""


class SuggestionFailed(Exception):
    """The Claude call failed, or Claude declined the request."""


def build_prompt(friend: Friend, occasion: str | None, budget: int) -> str:
    notes = "\n".join(f"- {note.text}" for note in friend.notes) or "- (no notes yet)"
    dates = "\n".join(f"- {o.name}: {o.date:%d %b %Y}" for o in friend.occasions) or "- (none)"
    return f"""Friend: {friend.name}

What I remember about them:
{notes}

Upcoming dates:
{dates}

Occasion: {occasion or "no particular occasion"}
Budget: up to S${budget}

Suggest 5 gift ideas."""


def suggest_gifts(
        friend: Friend, occasion: str | None = None, budget: int = 80
    ) -> list[GiftIdea]:
    """Raise `ClaudeSignInMissing` or `SuggestionFailed` when no ideas come back."""
    try:
        response = client.beta.messages.parse(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(friend, occasion, budget)}],
            output_format=GiftIdeas,
            output_config={"effort": "low"},
            # If the model declines a request, retry it once on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    # AuthenticationError is a kind of APIError, so it is caught first.
    except anthropic.AuthenticationError as error:
        raise ClaudeSignInMissing from error
    except anthropic.APIError as error:
        raise SuggestionFailed(str(error)) from error
    except ValidationError as error:
        raise SuggestionFailed("Claude's reply was cut off or didn't fit the shape.") from error

    if response.stop_reason == "refusal":
        raise SuggestionFailed("The model declined this one. Try rewording the notes.")
    if response.parsed_output is None:
        raise SuggestionFailed(f"No ideas came back (stop reason: {response.stop_reason}).")
    
    return response.parsed_output.ideas
