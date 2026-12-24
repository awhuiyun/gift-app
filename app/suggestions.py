"""Gift ideas from Claude. Knows nothing about HTTP.

Only this file knows that Claude is what writes the suggestions. Changing the
model, the prompt or the provider would change this file and nothing else.
"""
import json

import anthropic

from sqlmodel import SQLModel
from pydantic import ValidationError

from . import config  # noqa: F401  (loads .env before the client is built)
from .models import Friend
from .products import search_products
from .schemas import GiftIdea

MODEL = "claude-opus-5-5"

MAX_ROUNDS = 5

SYSTEM_PROMPT = """You help someone pick thoughtful gifts for their friends.
You get the notes they have jotted down about one friend over time.
Suggest gifts that clearly connect to something in those notes, and say which note
each idea comes from. Stay within the budget, in Singapore dollars.
Prefer things that can be bought or booked in Singapore.
Use the search_products tool to find real products and prices. When an idea matches
a product, use that product's exact name and price. If nothing fits, you can still
suggest the idea with an estimated price and no product."""

SEARCH_TOOL = {
    "name": "search_products",
    "description": (
        "Search a catalog of gifts sold in Singapore. Returns up to 5 products with "
        "their name and price in SGD, or an empty list. Use one or two plain keywords "
        "per search, like 'coffee', 'japan' or 'housewarming'."
    ),
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "One or two keywords"},
            "max_price_sgd": {"type": "number", "description": "Highest price to include"},
        },
        "required": ["query", "max_price_sgd"],
        "additionalProperties": False,
    },
}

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

def ask_claude(messages: list) -> anthropic.types.beta.BetaMessage:
    """One API call. Raise `ClaudeSignInMissing` or `SuggestionFailed` if it fails."""
    try:
        return client.beta.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=[SEARCH_TOOL],
            output_config={
                "effort": "low",
                "format": {"type": "json_schema", "schema": anthropic.transform_schema(GiftIdeas)},
            },
            # If the model declines a request, retry it once on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    # AuthenticationError is a kind of APIError, so it is caught first.
    except anthropic.AuthenticationError as error:
        raise ClaudeSignInMissing from error
    except anthropic.APIError as error:
        raise SuggestionFailed(str(error)) from error

def run_searches(response: anthropic.types.beta.BetaMessage) -> list[dict]:
    """Run every search Claude asked for, and return the results to send back."""
    results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"  search: {block.input}")
            products = search_products(**block.input)
            results.append(
                {"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(products)}
            )
    return results

def suggest_gifts(
    friend: Friend, occasion: str | None = None, budget: int = 80
) -> list[GiftIdea]:
    """Raise `ClaudeSignInMissing` or `SuggestionFailed` when no ideas come back."""
    messages = [{"role": "user", "content": build_prompt(friend, occasion, budget)}]

    for _ in range(MAX_ROUNDS):
        response = ask_claude(messages)
        if response.stop_reason != "tool_use":
            break
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": run_searches(response)})
    else:
        raise SuggestionFailed(f"Still searching after {MAX_ROUNDS} rounds, so I stopped.")

    if response.stop_reason == "refusal":
        raise SuggestionFailed("The model declined this one. Try rewording the notes.")
    if response.stop_reason != "end_turn":
        raise SuggestionFailed(f"No usable ideas (stop reason: {response.stop_reason}).")

    texts = [block.text for block in response.content if block.type == "text"]
    try:
        return GiftIdeas.model_validate_json(texts[-1]).ideas
    except (IndexError, ValidationError) as error:
        raise SuggestionFailed("Claude's reply didn't fit the shape.") from error