import os
from typing import List, Dict, Any, Tuple
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self, persist_dir: str, embed_model: str):
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=True)
        )
        self.collection = self.client.get_or_create_collection(name="findings")
        self.embedder = SentenceTransformer(embed_model)

    def _embed(self, texts: List[str]) -> List[List[float]]:
        vecs = self.embedder.encode(texts, normalize_embeddings=True)
        return vecs.tolist()

    def upsert_finding(self, finding_id: int, text: str, metadata: Dict[str, Any]):
        emb = self._embed([text])[0]
        self.collection.upsert(
            ids=[str(finding_id)],
            embeddings=[emb],
            documents=[text],
            metadatas=[metadata],
        )

    def similar(self, text: str, top_k: int = 3) -> List[Tuple[str, float, Dict[str, Any], str]]:
        emb = self._embed([text])[0]
        res = self.collection.query(
            query_embeddings=[emb],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        out = []
        ids = res.get("ids", [[]])[0]
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]

        for i, _id in enumerate(ids):
            dist = float(dists[i])
            score = 1.0 / (1.0 + dist)  # convert distance to similarity-ish score
            out.append((_id, score, metas[i] or {}, docs[i] or ""))
        return out