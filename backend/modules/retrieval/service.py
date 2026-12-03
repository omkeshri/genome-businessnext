import threading
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .schemas import RetrievalResponse, RetrievalResult
from .verifier import verify_relevance

CORPUS_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "data" / "policy_corpus"
RRF_K = 60


class RetrievalService:

    def __init__(self):
        self._documents: list[dict] = []
        self._bm25: BM25Okapi | None = None
        self._tfidf_vectorizer: TfidfVectorizer | None = None
        self._tfidf_matrix = None
        self._embeddings_model = None
        self._doc_embeddings = None
        self._embeddings_ready = False

        self._load_corpus()
        self._build_bm25()
        self._build_tfidf()
        threading.Thread(target=self._build_embeddings, daemon=True).start()

    # --- Part 2: Corpus Loader ---

    def _load_corpus(self):
        if not CORPUS_DIR.exists():
            return
        for path in sorted(CORPUS_DIR.glob("*.md")):
            text = path.read_text()
            doc_id = path.stem.split("_")[0]
            lines = text.strip().split("\n")
            title = lines[0].lstrip("# ") if lines else doc_id
            self._documents.append({
                "document_id": doc_id,
                "title": title,
                "filename": path.name,
                "content": text,
            })

    # --- Part 3: BM25 Index ---

    def _build_bm25(self):
        if not self._documents:
            return
        tokenized = [doc["content"].lower().split() for doc in self._documents]
        self._bm25 = BM25Okapi(tokenized)

    # --- Part 4: TF-IDF Fallback ---

    def _build_tfidf(self):
        if not self._documents:
            return
        self._tfidf_vectorizer = TfidfVectorizer()
        corpus = [doc["content"] for doc in self._documents]
        self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(corpus)

    # --- Part 5: SentenceTransformer (background) ---

    def _build_embeddings(self):
        try:
            from sentence_transformers import SentenceTransformer
            print("Loading embedding model (first run downloads ~80MB)...")
            self._embeddings_model = SentenceTransformer("all-MiniLM-L6-v2")
            corpus = [doc["content"] for doc in self._documents]
            self._doc_embeddings = self._embeddings_model.encode(corpus, convert_to_numpy=True)
            self._embeddings_ready = True
            print("Embedding model ready.")
        except Exception as e:
            print(f"Embedding model failed to load: {e}. Using TF-IDF fallback.")

    # --- Part 6: RRF Fusion + Search ---

    def _get_bm25_scores(self, query: str) -> np.ndarray:
        if self._bm25 is None:
            return np.zeros(len(self._documents))
        tokenized_query = query.lower().split()
        return self._bm25.get_scores(tokenized_query)

    def _get_semantic_scores(self, query: str) -> np.ndarray:
        if self._embeddings_ready and self._embeddings_model is not None:
            query_embedding = self._embeddings_model.encode([query], convert_to_numpy=True)
            scores = cosine_similarity(query_embedding, self._doc_embeddings)[0]
            return scores

        if self._tfidf_vectorizer is not None and self._tfidf_matrix is not None:
            query_vec = self._tfidf_vectorizer.transform([query])
            scores = cosine_similarity(query_vec, self._tfidf_matrix)[0]
            return scores

        return np.zeros(len(self._documents))

    def _rrf_fusion(self, bm25_scores: np.ndarray, semantic_scores: np.ndarray) -> list[tuple[int, float]]:
        bm25_ranks = np.argsort(-bm25_scores).argsort() + 1
        semantic_ranks = np.argsort(-semantic_scores).argsort() + 1

        rrf_scores = []
        seen_ids = set()
        for i in range(len(self._documents)):
            doc_id = self._documents[i]["document_id"]
            if doc_id in seen_ids:
                continue
            seen_ids.add(doc_id)
            score = 1.0 / (RRF_K + bm25_ranks[i]) + 1.0 / (RRF_K + semantic_ranks[i])
            rrf_scores.append((i, score))

        rrf_scores.sort(key=lambda x: x[1], reverse=True)
        return rrf_scores

    def search(self, query: str, top_k: int = 3) -> RetrievalResponse:
        # Part 8: Edge case — empty query
        if not query or not query.strip():
            return RetrievalResponse(status="not_found", reason="Empty query provided.")

        if not self._documents:
            return RetrievalResponse(status="not_found", reason="No documents in corpus.")

        bm25_scores = self._get_bm25_scores(query)
        semantic_scores = self._get_semantic_scores(query)
        ranked = self._rrf_fusion(bm25_scores, semantic_scores)

        # Top 10 candidates for LLM verification
        top_candidates = []
        for idx, score in ranked[:10]:
            doc = self._documents[idx]
            top_candidates.append(RetrievalResult(
                document_id=doc["document_id"],
                title=doc["title"],
                content=doc["content"],
                score=round(score, 6),
            ))

        # Part 7: LLM relevance verification
        try:
            verified = verify_relevance(query, top_candidates)
        except Exception:
            # Verifier failed — fallback to top_k from RRF without verification
            return RetrievalResponse(
                status="found",
                results=top_candidates[:top_k],
                reason=f"Returned top {top_k} by RRF score (verification unavailable).",
            )

        # Filter: direct first, then partial
        direct = [r for r in verified if r.relevance == "direct"]
        partial = [r for r in verified if r.relevance == "partial"]
        relevant = (direct + partial)[:top_k]

        if not relevant:
            return RetrievalResponse(
                status="not_found",
                reason="No documents in the corpus address this query.",
            )

        if direct:
            status = "found"
        else:
            status = "partial"

        return RetrievalResponse(
            status=status,
            results=relevant,
            reason=f"{len(direct)} direct and {len(partial)} partial match(es) found.",
        )
