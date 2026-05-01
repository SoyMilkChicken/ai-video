import os
from pathlib import Path

OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
AUDIO_DIR = OUTPUTS_DIR / "audio"

VOICES = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
DEFAULT_VOICE = os.environ.get("TTS_VOICE", "onyx")


def run(scenes: list[dict], voice: str = DEFAULT_VOICE) -> str:
    """Generate a single continuous TTS voiceover from all scene voiceovers.
    Returns the path to the generated mp3 file."""
    from openai import OpenAI

    if voice not in VOICES:
        voice = DEFAULT_VOICE

    parts = [s.get("voiceover", "").strip() for s in scenes if s.get("voiceover", "").strip()]
    if not parts:
        raise ValueError("No voiceover text found in storyboard scenes")

    # Join with a full pause marker between scenes so TTS breathes naturally
    full_text = "。\n".join(parts)

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    output_path = AUDIO_DIR / "voiceover.mp3"

    client = OpenAI()
    response = client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=full_text,
    )
    response.stream_to_file(str(output_path))

    print(f"[tts] {len(parts)} scenes, {len(full_text)} chars -> {output_path.name}")
    return str(output_path)
