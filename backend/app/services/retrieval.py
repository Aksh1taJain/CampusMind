import math
import json
from collections import Counter
from .documents import tokenize

def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

def rank_chunks(query: str, chunks: list[dict], limit: int = 6,
                query_embedding: list[float] | None = None) -> list[dict]:
    query_terms = list(dict.fromkeys(tokenize(query)))
    if not query_terms or not chunks:
        return []
    tokenized = [tokenize(item["content"]) for item in chunks]
    doc_freq = {term: sum(1 for doc in tokenized if term in set(doc)) for term in query_terms}
    avg_len = sum(map(len, tokenized)) / max(1, len(tokenized))
    scored = []
    lexical_scores = []
    for item, tokens in zip(chunks, tokenized):
        counts = Counter(tokens)
        length = len(tokens)
        lexical = 0.0
        for term in query_terms:
            tf = counts[term]
            if not tf:
                continue
            idf = math.log(1 + (len(chunks) - doc_freq[term] + 0.5) / (doc_freq[term] + 0.5))
            denom = tf + 1.5 * (1 - 0.75 + 0.75 * length / max(1, avg_len))
            lexical += idf * (tf * 2.5) / denom
        if " ".join(query_terms) in item["content"].lower():
            lexical += 1.0
        lexical_scores.append(lexical)
    max_lexical = max(lexical_scores, default=0.0) or 1.0

    for item, lexical in zip(chunks, lexical_scores):
        vector_score = None
        stored = item.get("embedding")
        if query_embedding and stored:
            try:
                vector_score = max(0.0, _cosine(query_embedding, stored))
            except (TypeError, ValueError):
                vector_score = None
        if vector_score is not None:
            combined = 0.55 * (lexical / max_lexical) + 0.45 * vector_score
        else:
            combined = lexical / max_lexical
        if combined > 0:
            scored.append({**item, "relevance_score": round(combined, 4),
                           "lexical_score": round(lexical, 4),
                           "semantic_score": round(vector_score, 4) if vector_score is not None else None})
    return sorted(scored, key=lambda item: item["relevance_score"], reverse=True)[:limit]
