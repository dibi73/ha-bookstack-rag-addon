"""Tests for the FakeEmbedder used by the rest of the suite.

Real SentenceTransformerEmbedder needs network + ~500 MB model download, so
it has its own opt-in integration test (skipped by default).
"""

from __future__ import annotations

import math
import sys
import types
from typing import ClassVar

import pytest
from app.embedder import FakeEmbedder, SentenceTransformerEmbedder


def test_fake_embedder_is_deterministic() -> None:
    e = FakeEmbedder(vector_size=8)
    v1 = e.embed("hello world")
    v2 = e.embed("hello world")
    assert v1 == v2


def test_fake_embedder_different_text_different_vector() -> None:
    e = FakeEmbedder(vector_size=8)
    assert e.embed("foo") != e.embed("bar")


def test_fake_embedder_returns_unit_vector() -> None:
    e = FakeEmbedder(vector_size=16)
    vec = e.embed("anything")
    norm = math.sqrt(sum(x * x for x in vec))
    assert abs(norm - 1.0) < 1e-6
    assert len(vec) == 16


def test_fake_embedder_batch_matches_singles() -> None:
    e = FakeEmbedder(vector_size=8)
    batch = e.embed_batch(["a", "b", "c"])
    assert batch == [e.embed("a"), e.embed("b"), e.embed("c")]


def test_sentence_transformer_embedder_unloaded_raises() -> None:
    e = SentenceTransformerEmbedder(model_name="dummy")
    with pytest.raises(RuntimeError, match="not loaded"):
        _ = e.vector_size


class _FakeST:
    """Stand-in for SentenceTransformer that records how it was constructed."""

    calls: ClassVar[list[bool]] = []
    native_ok = True

    def __init__(self, name: str, *, trust_remote_code: bool) -> None:
        type(self).calls.append(trust_remote_code)
        if not trust_remote_code and not type(self).native_ok:
            msg = f"{name} requires trust_remote_code=True"
            raise ValueError(msg)

    def get_embedding_dimension(self) -> int:
        return 768


@pytest.fixture
def fake_st(monkeypatch: pytest.MonkeyPatch) -> type[_FakeST]:
    module = types.ModuleType("sentence_transformers")
    module.SentenceTransformer = _FakeST  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "sentence_transformers", module)
    _FakeST.calls = []
    _FakeST.native_ok = True
    return _FakeST


def test_load_prefers_native_architecture(fake_st: type[_FakeST]) -> None:
    e = SentenceTransformerEmbedder(model_name="nomic-ai/nomic-embed-text-v1.5")
    e.load()
    assert fake_st.calls == [False]
    assert e.vector_size == 768


def test_load_falls_back_to_remote_code(fake_st: type[_FakeST]) -> None:
    fake_st.native_ok = False
    e = SentenceTransformerEmbedder(model_name="some/custom-model")
    e.load()
    assert fake_st.calls == [False, True]
