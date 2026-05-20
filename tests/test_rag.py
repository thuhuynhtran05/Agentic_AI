import pytest
from app.services.document_processor import chunk_text, process_document
from app.core.tools import _calculate


def test_chunk_text_basic():
    text = "a" * 2500
    chunks = chunk_text(text, chunk_size=1000, overlap=200)
    assert len(chunks) == 3
    for chunk in chunks:
        assert len(chunk) <= 1000


def test_chunk_text_overlap():
    text = "hello world " * 100
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    # Verify overlap: end of chunk n appears at start of chunk n+1
    assert chunks[0][-20:] == chunks[1][:20]


def test_process_document_returns_chunks():
    docs = process_document("Test Doc", "word " * 300, None, chunk_size=200, overlap=50)
    assert len(docs) > 1
    for doc in docs:
        assert "id" in doc
        assert doc["title"] == "Test Doc"
        assert "content" in doc


def test_calculate_basic():
    assert _calculate("2 + 2") == "4"
    assert _calculate("sqrt(16)") == "4.0"


def test_calculate_invalid():
    result = _calculate("import os")
    assert "error" in result.lower() or "Error" in result
