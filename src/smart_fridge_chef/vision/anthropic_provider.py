"""Wywołanie Claude (Anthropic): zdjęcia + prompt -> ScanResult z surowymi ID od modelu."""

import base64

from anthropic import Anthropic

from smart_fridge_chef.vision.images import prepare_image
from smart_fridge_chef.vision.schema import Photo, ScanResult

MAX_TOKENS = 16000


def build_content(photos: list[Photo], max_side: int) -> list[dict]:
    content: list[dict] = []
    for number, photo in enumerate(photos, start=1):
        encoded = base64.standard_b64encode(prepare_image(photo.data, max_side)).decode("ascii")
        content.append({"type": "text", "text": f"Photo {number}, zone: {photo.zone}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": encoded}})
    return content


def call(
    photos: list[Photo],
    system_prompt: str,
    model: str,
    max_side: int,
    client: Anthropic | None = None,
) -> ScanResult:
    client = client or Anthropic()
    response = client.messages.parse(
        model=model,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        messages=[{"role": "user", "content": build_content(photos, max_side)}],
        output_format=ScanResult,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"{model} odmówił odpowiedzi: {response.stop_details}")
    if response.parsed_output is None:
        raise RuntimeError(f"{model} nie zwrócił poprawnego JSON (stop_reason: {response.stop_reason})")
    return response.parsed_output
