import base64
from io import BytesIO
from types import SimpleNamespace

import pytest
from PIL import Image

from smart_fridge_chef.vision.anthropic_provider import build_content
from smart_fridge_chef.vision.client import scan
from smart_fridge_chef.vision.schema import DetectedItem, Photo, ScanResult


def make_jpeg(width: int = 4000, height: int = 3000) -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (width, height)).save(buffer, format="JPEG")
    return buffer.getvalue()


class FakeMessages:
    def __init__(self, parsed_output: ScanResult | None, stop_reason: str = "end_turn"):
        self.parsed_output = parsed_output
        self.stop_reason = stop_reason
        self.calls: list[dict] = []

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(parsed_output=self.parsed_output, stop_reason=self.stop_reason, stop_details=None)


def test_build_content_labels_each_photo_and_embeds_jpeg():
    photos = [Photo(zone="door", data=make_jpeg()), Photo(zone="extra", data=make_jpeg())]
    content = build_content(photos, max_side=1000)

    assert content[0] == {"type": "text", "text": "Photo 1, zone: door"}
    assert content[2]["text"] == "Photo 2, zone: extra"
    source = content[1]["source"]
    assert content[1]["type"] == "image"
    assert source["type"] == "base64"
    assert source["media_type"] == "image/jpeg"
    assert Image.open(BytesIO(base64.b64decode(source["data"]))).size == (1000, 750)


def test_scan_routes_claude_models_to_anthropic():
    parsed = ScanResult(items=[DetectedItem(ingredient_id="eggs", label="jajka", quantity=6, unit="pcs", confidence="high")])
    client = SimpleNamespace(messages=FakeMessages(parsed))

    result = scan([Photo(zone="door", data=make_jpeg())], model="claude-test", client=client)

    assert result.items[0].ingredient_id == "egg"
    call = client.messages.calls[0]
    assert call["model"] == "claude-test"
    assert call["output_format"] is ScanResult
    assert "egg | jajko | pcs" in call["system"]


def test_scan_raises_on_refusal():
    client = SimpleNamespace(messages=FakeMessages(None, stop_reason="refusal"))

    with pytest.raises(RuntimeError, match="odmówił"):
        scan([Photo(zone="door", data=make_jpeg())], model="claude-test", client=client)
