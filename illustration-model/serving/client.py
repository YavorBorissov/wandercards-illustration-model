"""
Step 3 — Inference client.

Checked: June 2026
Platform: fal.ai  fal-ai/flux-2/lora  ($0.012 / megapixel, commercial rights)
Docs: https://fal.ai/models/fal-ai/flux-2/lora/api

The ONLY public function is generate_illustration(subject, detail).
There is no style parameter.  The style IS the model.
Adding a style argument would violate the Wandercards product contract
(see illustration-model/CLAUDE.md, non-negotiable rules).

Required environment variables (see .env.example):
    FAL_KEY      — fal.ai API key
    LORA_URL     — HTTPS URL to the uploaded .safetensors on fal.ai storage
"""

from __future__ import annotations

import os
from io import BytesIO

import fal_client
from PIL import Image

# ---------------------------------------------------------------------------
# Internal constants — callers never see or set these
# ---------------------------------------------------------------------------

_ENDPOINT = "fal-ai/flux-2/lora"

_LORA_SCALE = 1.0          # strength of the style adapter (0.0 – 2.0)

# Fixed suffix appended to every prompt; never exposed to callers.
_STYLE_SUFFIX = (
    "wndrcrdstyle, illustration, flat bold colour, clean edges, "
    "no text, no lettering, no watermark"
)

_NEGATIVE_PROMPT = (
    "text, letters, words, watermark, signature, photograph, realistic, "
    "3d render, noise, grain, blurry, low quality, deformed"
)

_IMAGE_SIZE = "square_hd"   # 1024×1024; change to "landscape_4_3" etc. if needed
_STEPS = 28
_GUIDANCE = 3.5
_NUM_IMAGES = 1


def _build_prompt(subject: str, detail: str | None) -> str:
    parts = [subject]
    if detail:
        parts.append(detail)
    parts.append(_STYLE_SUFFIX)
    return ", ".join(parts)


def _lora_url() -> str:
    url = os.environ.get("LORA_URL", "")
    if not url:
        raise EnvironmentError(
            "LORA_URL environment variable is not set. "
            "Upload your trained .safetensors to fal.ai storage and set its URL."
        )
    return url


def generate_illustration(subject: str, detail: str | None = None) -> Image.Image:
    """
    Generate a Wandercards-style illustration.

    Args:
        subject: What to illustrate, e.g. "Eiffel Tower from the Champ de Mars".
        detail:  Optional extra context, e.g. "sunset lighting".

    Returns:
        A PIL Image of the generated illustration (no text overlaid).
    """
    prompt = _build_prompt(subject, detail)

    result = fal_client.subscribe(
        _ENDPOINT,
        arguments={
            "prompt": prompt,
            "negative_prompt": _NEGATIVE_PROMPT,
            "loras": [{"path": _lora_url(), "scale": _LORA_SCALE}],
            "image_size": _IMAGE_SIZE,
            "num_inference_steps": _STEPS,
            "guidance_scale": _GUIDANCE,
            "num_images": _NUM_IMAGES,
            "enable_safety_checker": False,
        },
    )

    image_url = result["images"][0]["url"]

    import urllib.request
    with urllib.request.urlopen(image_url) as resp:
        return Image.open(BytesIO(resp.read())).convert("RGB")
