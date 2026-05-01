import json
from pathlib import Path

MODEL = "claude-sonnet-4-20250514"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

_REQUIRED_FIELDS = [
    "persona_name", "visual_identity", "outfit", "setting",
    "lighting", "camera_style", "motion_style", "brand_tone", "negative_prompt",
]

_USER_TEMPLATE = """Design a consistent video character for this fitness education content.

Topic: {topic}
Target Audience: {audience}
Brand Tone: {tone}

The character is Coach Miao (Miao Laoshi) - a practical fitness and rehabilitation coach.
This character appears in EVERY scene. Visual consistency across all clips is critical.

Return exactly this JSON structure (keep every field concise - these are injected directly into video generation prompts):
{{
  "persona_name": "Coach Miao",
  "visual_identity": "gender, approximate age, build, hair color and style, skin tone - one sentence",
  "outfit": "exact clothing worn in every shot - color, style, fit - be specific",
  "setting": "background environment - e.g. clean white studio, bright modern gym with minimal background",
  "lighting": "lighting setup - e.g. soft front fill light, warm natural daylight, even exposure",
  "camera_style": "default framing - e.g. medium shot from front, portrait 9:16 orientation, stable",
  "motion_style": "how Coach Miao moves - e.g. slow controlled demonstrations, deliberate movements",
  "brand_tone": "visual energy in one sentence - e.g. calm and authoritative, professional and warm",
  "negative_prompt": "comma-separated things to exclude from all scenes - e.g. multiple people, text overlays, blurry background, low quality, distorted limbs, dark setting"
}}

Return only valid JSON. No markdown fences, no explanation."""


def run(brief_or_strategy: dict) -> dict:
    import anthropic
    client = anthropic.Anthropic()

    topic = brief_or_strategy.get("topic", brief_or_strategy.get("hook", "fitness coaching"))
    audience = brief_or_strategy.get("target_audience", "general fitness audience")
    tone = brief_or_strategy.get("brand_tone", "professional and approachable")

    message = client.messages.create(
        model=MODEL,
        max_tokens=768,
        system="You are a video art director for short-form fitness content. Return only valid JSON.",
        messages=[{
            "role": "user",
            "content": _USER_TEMPLATE.format(topic=topic, audience=audience, tone=tone),
        }],
    )

    card = json.loads(message.content[0].text.strip())

    missing = [f for f in _REQUIRED_FIELDS if f not in card]
    if missing:
        raise ValueError(f"Character card missing required fields: {missing}")

    OUTPUTS_DIR.mkdir(exist_ok=True)
    (OUTPUTS_DIR / "character_card.json").write_text(
        json.dumps(card, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return card
