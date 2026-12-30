import math
import re
from collections import Counter
from typing import Optional

from app.core.config import ALLOW_LATEST_FALLBACK
from app.core.document_store import (
    get_document_chunks,
    get_latest_doc_id,
    get_latest_filename,
)
from app.db.qdrant_service import qdrant_service
from app.services.embedding_service import embedding_service

STOPWORDS = {
    "a", "about", "an", "and", "any", "are", "as", "at", "be", "been", "by",
    "can", "could", "did", "do", "does", "for", "from", "had", "has", "have",
    "how", "i", "in", "into", "is", "it", "me", "my", "of", "on", "or", "our",
    "resume", "role", "say", "should", "tell", "that", "the", "their", "them",
    "there", "these", "they", "this", "those", "to", "use", "used", "using",
    "was", "we", "were", "what", "when", "where", "which", "who", "why", "with",
    "would", "you", "your",
}

# Empirically calibrated on BAAI/bge-small-en-v1.5:
# out-of-scope queries score ~0.42-0.44 while resume-relevant matches score ~0.58-0.75+.
DEFAULT_MIN_DENSE_SCORE = 0.50
RRF_K = 60

TOKEN_RE = re.compile(r"[a-z0-9]+(?:\+\+|#)|[a-z0-9]+(?:[./-][a-z0-9]+)*", re.IGNORECASE)


def tokenize(text: str, drop_stopwords: bool = True) -> list[str]:
    """Tokenize text preserving tech terms like c++, ci/cd, node.js."""
    raw_tokens = TOKEN_RE.findall((text or "").lower())
    if not drop_stopwords:
        return raw_tokens
    return [tok for tok in raw_tokens if tok not in STOPWORDS and len(tok) > 1]


def score_bm25(
    query_tokens: list[str],
    docs_tokens: list[list[str]],
    k1: float = 1.5,
    b: float = 0.75,
) -> list[tuple[float, int]]:
    """
    Compute BM25 scores and distinct keyword hit counts for each document.
    Returns list of (bm25_score, keyword_hits) aligned with docs_tokens.
    """
    if not query_tokens or not docs_tokens:
        return [(0.0, 0) for _ in docs_tokens]

    n_docs = len(docs_tokens)
    avgdl = sum(len(doc) for doc in docs_tokens) / max(1, n_docs)

    unique_q = list(dict.fromkeys(query_tokens))
    df: dict[str, int] = {
        term: sum(1 for doc in docs_tokens if term in doc)
        for term in unique_q
    }

    scores: list[tuple[float, int]] = []
    for doc in docs_tokens:
        if not doc:
            scores.append((0.0, 0))
            continue
        tf = Counter(doc)
        doc_len = len(doc)
        total = 0.0
        hits = 0
        for term in unique_q:
            freq = tf.get(term, 0)
            if freq == 0:
                continue
            hits += 1
            term_df = df[term]
            idf = math.log((n_docs - term_df + 0.5) / (term_df + 0.5) + 1.0)
            denom = freq + k1 * (1.0 - b + b * (doc_len / max(1.0, avgdl)))
            total += idf * ((freq * (k1 + 1.0)) / denom)
        scores.append((total, hits))

    return scores


def _chunk_key(payload: dict) -> str:
    if payload.get("chunk_index") is not None:
        return f"idx:{payload['chunk_index']}"
    return f"txt:{payload.get('text', '')}"


class RetrievalService:

    def retrieve(
        self,
        question: str,
        top_k: int = 5,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
        min_dense_score: float = DEFAULT_MIN_DENSE_SCORE,
    ) -> list[dict]:
        target_doc_id = doc_id
        target_filename = filename

        if not target_doc_id and not target_filename:
            if not ALLOW_LATEST_FALLBACK:
                return []
            target_doc_id = get_latest_doc_id() or qdrant_service.get_latest_doc_id()
            if not target_doc_id:
                target_filename = get_latest_filename() or qdrant_service.get_latest_document()

        if not target_doc_id and not target_filename:
            return []

        query_embedding = embedding_service.embed_chunks([question])[0]

        dense_limit = max(top_k * 4, 20)
        dense_results = qdrant_service.search(
            query_embedding,
            doc_id=target_doc_id,
            filename=target_filename,
            limit=dense_limit,
        )

        # Build unified candidate map from dense hits + all cached/Qdrant document chunks
        candidates: dict[str, dict] = {}
        dense_ranks: dict[str, int] = {}

        for rank, res in enumerate(dense_results, start=1):
            payload = dict(res.payload or {})
            key = _chunk_key(payload)
            candidates[key] = {
                "payload": payload,
                "dense_score": float(res.score),
            }
            dense_ranks[key] = rank

        all_doc_chunks = get_document_chunks(
            doc_id=target_doc_id,
            filename=target_filename,
        )
        for chunk in all_doc_chunks:
            key = _chunk_key(chunk)
            if key not in candidates:
                candidates[key] = {
                    "payload": chunk,
                    "dense_score": 0.0,
                }

        if not candidates:
            return []

        # BM25 keyword scoring over all candidate chunks
        keys = list(candidates.keys())
        query_tokens = tokenize(question, drop_stopwords=True)
        docs_tokens = [
            tokenize(candidates[k]["payload"].get("text", ""), drop_stopwords=True)
            for k in keys
        ]
        bm25_results = score_bm25(query_tokens, docs_tokens)

        bm25_ranked = sorted(
            [
                (k, bm25_score, kw_hits)
                for k, (bm25_score, kw_hits) in zip(keys, bm25_results)
                if bm25_score > 0.0
            ],
            key=lambda item: item[1],
            reverse=True,
        )
        bm25_ranks: dict[str, int] = {
            k: rank for rank, (k, _, _) in enumerate(bm25_ranked, start=1)
        }
        bm25_meta: dict[str, tuple[float, int]] = {
            k: (bm25_score, kw_hits) for k, bm25_score, kw_hits in bm25_ranked
        }

        # Reciprocal Rank Fusion + calibrated similarity floor / keyword gate
        fused: list[dict] = []
        for key in keys:
            cand = candidates[key]
            dense_score = cand["dense_score"]
            bm25_score, kw_hits = bm25_meta.get(key, (0.0, 0))

            # Keep if either dense similarity passes the floor OR an exact keyword matched
            if dense_score < min_dense_score and kw_hits == 0:
                continue

            rrf_score = 0.0
            in_dense = key in dense_ranks
            in_bm25 = key in bm25_ranks
            if in_dense:
                rrf_score += 1.0 / (RRF_K + dense_ranks[key])
            if in_bm25:
                rrf_score += 1.0 / (RRF_K + bm25_ranks[key])

            match_type = (
                "hybrid"
                if (in_dense and dense_score >= min_dense_score and in_bm25)
                else "keyword"
                if in_bm25 and dense_score < min_dense_score
                else "dense"
            )

            fused.append(
                {
                    "payload": cand["payload"],
                    "dense_score": dense_score,
                    "bm25_score": bm25_score,
                    "rrf_score": rrf_score,
                    "match_type": match_type,
                }
            )

        fused.sort(
            key=lambda item: (item["rrf_score"], item["dense_score"], item["bm25_score"]),
            reverse=True,
        )

        # Parent-child deduplication preserving highest-ranked parent block
        output: list[dict] = []
        seen_parents: set[str] = set()

        for item in fused:
            payload = item["payload"]
            parent_id = payload.get("parent_id")
            parent_text = payload.get("parent_text")
            child_text = payload.get("text", "")

            if parent_id:
                if parent_id in seen_parents:
                    continue
                seen_parents.add(parent_id)

            output.append(
                {
                    "score": round(item["dense_score"] if item["dense_score"] > 0 else item["rrf_score"], 4),
                    "text": parent_text or child_text,
                    "source": payload.get("source", "resume.pdf"),
                    "doc_id": payload.get("doc_id"),
                    "section": payload.get("section"),
                    "role_header": payload.get("role_header"),
                    "matched_snippet": payload.get("raw_text") or child_text,
                    "parent_id": parent_id,
                    "rrf_score": round(item["rrf_score"], 6),
                    "bm25_score": round(item["bm25_score"], 4),
                    "match_type": item["match_type"],
                }
            )
            if len(output) >= top_k:
                break

        return output


retrieval_service = RetrievalService()
