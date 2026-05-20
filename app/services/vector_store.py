import os
import json
import uuid
import numpy as np
from typing import List, Optional
from sentence_transformers import SentenceTransformer
import faiss


class VectorStoreService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", index_path: str = "data/faiss_index"):
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index_path = index_path
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner-product for cosine sim
        self.documents: List[dict] = []  # [{id, title, content, metadata}]
        self._load_if_exists()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_documents(self, docs: List[dict]) -> int:
        """Embed and index a list of dicts with keys: id, title, content, metadata."""
        if not docs:
            return 0
        texts = [d["content"] for d in docs]
        embeddings = self._embed(texts)
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        self.documents.extend(docs)
        self._save()
        return len(docs)

    def similarity_search(self, query: str, k: int = 5) -> List[dict]:
        if self.index.ntotal == 0:
            return []
        q_vec = self._embed([query])
        faiss.normalize_L2(q_vec)
        scores, indices = self.index.search(q_vec, min(k, self.index.ntotal))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            doc = self.documents[idx].copy()
            doc["score"] = float(score)
            results.append(doc)
        return results

    def document_count(self) -> int:
        return len(self.documents)

    def clear(self):
        self.index = faiss.IndexFlatIP(self.dimension)
        self.documents = []
        self._save()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _save(self):
        os.makedirs(self.index_path, exist_ok=True)
        faiss.write_index(self.index, os.path.join(self.index_path, "index.faiss"))
        with open(os.path.join(self.index_path, "documents.json"), "w", encoding="utf-8") as f:
            json.dump(self.documents, f, ensure_ascii=False, default=str)

    def _load_if_exists(self):
        idx_file = os.path.join(self.index_path, "index.faiss")
        doc_file = os.path.join(self.index_path, "documents.json")
        if os.path.exists(idx_file) and os.path.exists(doc_file):
            self.index = faiss.read_index(idx_file)
            with open(doc_file, encoding="utf-8") as f:
                self.documents = json.load(f)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _embed(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
