from pathlib import Path


CORPUS_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "data" / "policy_corpus"


class RetrievalService:
    def __init__(self):
        self._documents: list[dict] = []
        # TODO: load corpus, build BM25 index, load embedding model

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        # TODO: BM25 + semantic hybrid search with RRF fusion
        return []
