import json
from pathlib import Path

MODEL = "claude-sonnet-4-20250514"
KB_DIR = Path(__file__).parent.parent / "knowledge_base"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"


def _load_knowledge_base() -> str:
    if not KB_DIR.exists():
        return "(knowledge base not found)"
    chunks = []
    for md_file in sorted(KB_DIR.glob("*.md")):
        title = md_file.stem.replace("_", " ").title()
        chunks.append(f"## {title}\n\n{md_file.read_text(encoding='utf-8')}")
    return "\n\n---\n\n".join(chunks)


def run(topic: str) -> dict:
    import anthropic
    client = anthropic.Anthropic()
    kb = _load_knowledge_base()

    user_content = f"""Topic: {topic}

Knowledge Base:
{kb}

Generate a content brief for a short-form vertical video (YouTube Shorts / TikTok, 30-45 seconds).

Return a JSON object with exactly these fields:
{{
  "topic": "...",
  "target_audience": "...",
  "viewer_problem": "...",
  "core_teaching_point": "...",
  "content_angle": "...",
  "short_video_structure": ["hook", "common mistake", "biomechanics explanation", "correction", "takeaway"],
  "platform": "shorts",
  "target_duration_sec": 35
}}

Rules:
- target_duration_sec must be an integer between 30 and 45
- short_video_structure must be an array of strings in narrative order
- All other fields must be strings
- Return only valid JSON, no markdown fences or extra text"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system="You are a short-form content strategist for fitness education. Return only valid JSON.",
        messages=[{"role": "user", "content": user_content}],
    )

    brief = json.loads(message.content[0].text.strip())

    OUTPUTS_DIR.mkdir(exist_ok=True)
    (OUTPUTS_DIR / "content_brief.json").write_text(
        json.dumps(brief, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return brief
