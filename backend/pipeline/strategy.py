import json
import os
from pathlib import Path
import anthropic

CLIENT = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL = "claude-sonnet-4-20250514"
OUTPUTS = Path(__file__).parent.parent / "outputs"

SYSTEM_PROMPT = """You are a short-form video strategist specializing in fitness content.
Given a product script, extract a content strategy for a 30–60 second vertical video.
Return ONLY valid JSON — no markdown, no explanation."""

USER_TEMPLATE = """Product script:
---
{script}
---

Return a JSON object with exactly these fields:
{{
  "hook": "one punchy opening line that stops the scroll",
  "pain_point": "the core problem the viewer feels",
  "solution": "what the product/coach offers",
  "proof": "one concrete example or result",
  "cta": "the single call-to-action",
  "tone": "tone descriptor (e.g. energetic, calm, authoritative)",
  "target_audience": "who this is for in one phrase",
  "shot_count": 7
}}"""


def run(product_script: str) -> dict:
    message = CLIENT.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": USER_TEMPLATE.format(script=product_script),
            }
        ],
        system=SYSTEM_PROMPT,
    )

    raw = message.content[0].text.strip()
    strategy = json.loads(raw)

    OUTPUTS.mkdir(exist_ok=True)
    out_path = OUTPUTS / "strategy.json"
    out_path.write_text(json.dumps(strategy, ensure_ascii=False, indent=2))

    return strategy
