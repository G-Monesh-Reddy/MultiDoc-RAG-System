from urllib import response

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from google import genai
from config import GOOGLE_API_KEY

# 🔑 Configure Gemini
if GOOGLE_API_KEY:
    client = genai.Client(api_key=GOOGLE_API_KEY)
else:
    raise Exception("GOOGLE_API_KEY not found")

class HybridVectorStore:
    def __init__(self):
        # 🔥 Detect embedding dimension dynamically
        sample_embedding = self.get_embedding("hello world")
        self.dimension = len(sample_embedding)

        print(f"[INFO] Embedding dimension detected: {self.dimension}")

        # FAISS index
        self.faiss_index = faiss.IndexFlatL2(self.dimension)

        # Storage
        self.chunks_data = []
        self.tokenized_corpus = []
        self.bm25 = None

    # 🔥 SINGLE embedding
    def get_embedding(self, text: str) -> np.ndarray:
        try:
            response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=text
            )

            return np.array(response.embeddings[0].values, dtype="float32")

        except Exception as e:
            print(f"[ERROR] Embedding failed: {e}")
            raise Exception("Embedding failed")  # ❌ no silent failure

    # 🔥 SAFE batch embedding (no API misuse)
    def get_embeddings_batch(self, texts: list[str]) -> np.ndarray:
        embeddings = []
        for text in texts:
            emb = self.get_embedding(text)
            embeddings.append(emb)
        return np.array(embeddings, dtype="float32")

    # 🔥 ADD DATA
    def add_chunks(self, chunks: list[dict]):
        if not chunks:
            return

        texts = [c["text"] for c in chunks]

        # 1. Dense embeddings (FAISS)
        embeddings = self.get_embeddings_batch(texts)

        # Safety check
        if embeddings.shape[1] != self.dimension:
            raise Exception(
                f"Embedding dimension mismatch: expected {self.dimension}, got {embeddings.shape[1]}"
            )

        self.faiss_index.add(embeddings)

        # 2. Store metadata
        self.chunks_data.extend(chunks)

        # 3. BM25 setup
        tokenized = [text.lower().split() for text in texts]
        self.tokenized_corpus.extend(tokenized)
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    # 🔥 HYBRID SEARCH
    def hybrid_search(self, query: str, top_k: int = 5) -> list[dict]:
        if not self.chunks_data:
            return []

        k = min(top_k, len(self.chunks_data))

        # 1. Dense search (FAISS)
        query_embedding = self.get_embedding(query).reshape(1, -1)

        if query_embedding.shape[1] != self.dimension:
            raise Exception(
                f"Query embedding dimension mismatch: expected {self.dimension}, got {query_embedding.shape[1]}"
            )

        distances, faiss_indices = self.faiss_index.search(query_embedding, k * 2)

        # 2. Sparse search (BM25)
        tokenized_query = query.lower().split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        bm25_indices = np.argsort(bm25_scores)[::-1][:k * 2]

        # 3. RRF Fusion
        k_const = 60
        rrf_scores = {}

        # FAISS contribution
        for rank, idx in enumerate(faiss_indices[0]):
            if idx != -1:
                rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (k_const + rank + 1)

        # BM25 contribution
        for rank, idx in enumerate(bm25_indices):
            rrf_scores[idx] = rrf_scores.get(idx, 0) + 1 / (k_const + rank + 1)

        # Sort results
        sorted_indices = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)

        results = [self.chunks_data[idx] for idx, _ in sorted_indices[:k]]

        return results


# 🔥 Global instance
vector_store = HybridVectorStore()