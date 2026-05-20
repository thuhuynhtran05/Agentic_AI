import uuid
from typing import List


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks by character count."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start += chunk_size - overlap
    return chunks


def process_document(title: str, content: str, metadata: dict | None, chunk_size: int, overlap: int) -> List[dict]:
    """Return a list of chunk dicts ready for vector store ingestion."""
    chunks = chunk_text(content, chunk_size, overlap)
    doc_id = str(uuid.uuid4())
    return [
        {
            "id": f"{doc_id}-{i}",
            "title": title,
            "content": chunk,
            "metadata": {**(metadata or {}), "chunk_index": i, "total_chunks": len(chunks)},
        }
        for i, chunk in enumerate(chunks)
    ]
