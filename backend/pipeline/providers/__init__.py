from .local import generate as _local_generate
from .kling import generate as _kling_generate
from .seedance import generate as _seedance_generate

_REGISTRY = {
    "local": _local_generate,
    "kling": _kling_generate,
    "seedance": _seedance_generate,
}


def generate_clip(
    provider: str,
    prompt: str,
    first_frame_path: str | None,
    output_path: str,
    duration: int,
    width: int = 720,
    height: int = 1280,
) -> None:
    if provider not in _REGISTRY:
        raise ValueError(f"Unknown video provider '{provider}'. Options: {sorted(_REGISTRY)}")
    _REGISTRY[provider](
        prompt=prompt,
        first_frame_path=first_frame_path,
        output_path=output_path,
        duration=duration,
        width=width,
        height=height,
    )
