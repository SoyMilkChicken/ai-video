import json
import os
from pathlib import Path

import anthropic

from pipeline import character as char_mod

CLIENT = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL = "claude-sonnet-4-20250514"
OUTPUTS = Path(__file__).parent.parent / "outputs"

SYSTEM_PROMPT = (
    "You are a short-form video scriptwriter for fitness content. "
    "Given a content strategy and a character/style card, write shot-by-shot scripts "
    "for a vertical video. Every shot must star the same coach persona in the same outfit "
    "and setting. Aim for 5-6 seconds per shot — keep each action simple and completable "
    "in that time. No lip sync or audio sync needed. "
    "Return ONLY valid JSON — no markdown, no explanation."
)

USER_TEMPLATE = """Content strategy:
{strategy}

Character and style card (apply to EVERY shot):
{card}

Write exactly {shot_count} shots following this narrative arc:
Hook -> Pain -> Solution -> Example/Proof -> CTA

Rules for visual_prompt:
- Describe only {persona_name}'s action and pose for that specific shot
- Do NOT restate outfit or setting — those are fixed by the character card
- Keep it one or two sentences max — action verbs, specific body part, direction
- No audio, no lip sync, no text elements unless shot requires an overlay

Return a JSON array where each element is:
{{
  "shot_number": 1,
  "duration_sec": 5,
  "narrative_role": "hook | pain | solution | example | cta",
  "on_screen_text": "text overlay for this shot, max 8 words, or empty string if none",
  "voiceover": "what the coach says, 1-2 sentences",
  "visual_prompt": "action description only — what {persona_name} does in this shot",
  "character_note": "expression or body language cue for this shot"
}}"""


def run(strategy: dict) -> tuple[list[dict], dict]:
    """Generate character card then shot scripts.

    Returns (shots, card). Saves both outputs/character_card.json and outputs/shots.json.
    """
    card = char_mod.run(strategy)

    shot_count = min(max(strategy.get("shot_count", 7), 6), 8)
    persona_name = card.get("persona_name", "the coach")

    message = CLIENT.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": USER_TEMPLATE.format(
                    strategy=json.dumps(strategy, ensure_ascii=False, indent=2),
                    card=json.dumps(card, ensure_ascii=False, indent=2),
                    shot_count=shot_count,
                    persona_name=persona_name,
                ),
            }
        ],
        system=SYSTEM_PROMPT,
    )

    raw = message.content[0].text.strip()
    shots = json.loads(raw)

    OUTPUTS.mkdir(exist_ok=True)
    (OUTPUTS / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    print(f"[script] {len(shots)} shots saved.")

    return shots, card
