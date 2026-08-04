import pytest

from src.generation.client import _extract_text


class _Block:
    def __init__(self, type_, text=None, thinking=None):
        self.type = type_
        if text is not None:
            self.text = text
        if thinking is not None:
            self.thinking = thinking


class _FakeResponse:
    def __init__(self, content):
        self.content = content


def test_extract_text_returns_text_block_when_first():
    response = _FakeResponse([_Block("text", text="Merhaba")])
    assert _extract_text(response) == "Merhaba"


def test_extract_text_skips_leading_thinking_block():
    # Asıl hata buydu: extended thinking açıkken content[0] ThinkingBlock
    # oluyordu (.text yok), response.content[0].text AttributeError
    # fırlatıyordu.
    response = _FakeResponse(
        [
            _Block("thinking", thinking="düşünüyorum..."),
            _Block("text", text="Cevap burada"),
        ]
    )
    assert _extract_text(response) == "Cevap burada"


def test_extract_text_raises_controlled_error_when_no_text_block():
    response = _FakeResponse([_Block("thinking", thinking="sadece düşünce")])
    with pytest.raises(RuntimeError):
        _extract_text(response)
