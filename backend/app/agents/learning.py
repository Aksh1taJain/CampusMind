from .llm import generate_text
from ..services.retrieval import rank_chunks
from ..services.embeddings import embed_query

def answer_from_resources(question: str, resources: list[dict], mode: str) -> dict:
    if not resources:
        raise ValueError("No matching course resources were found. Upload or select a resource first.")
    query_vector = embed_query(question)
    ranked = rank_chunks(question, resources, limit=7, query_embedding=query_vector)
    if not ranked:
        raise ValueError("The uploaded resources do not contain a clear text match for this question.")
    context_parts = []
    for item in ranked:
        context_parts.append(
            f"[Source {item['resource_id']}: {item['filename']}, {item['locator']}]\n{item['content']}"
        )
    context = "\n\n".join(context_parts)
    style = (
        "Use concise exam-revision language. Prioritise the essential definition, formula, steps and one short example if supported."
        if mode == "quick_revision"
        else "Explain step by step, define terms, and give a simple example only when supported by the source text."
    )
    prompt = f"""You are CampusMind's Adaptive Learning Agent.
Answer the student's question using only the supplied retrieved course excerpts.
If the excerpts do not support the answer, say what is missing rather than guessing.
{style}
Cite every important claim with the exact source marker, for example [Source 12: lecture.pdf, page 4].
Do not invent page numbers, formulas, examples, or exam predictions.
QUESTION: {question}
RETRIEVED COURSE EXCERPTS:
{context}
"""
    answer = generate_text(prompt)
    return {
        "agent": "Adaptive Learning Agent",
        "answer": answer,
         "retrieval_method": "Hybrid BM25 + Gemini embeddings" if query_vector else "BM25 lexical fallback",
        "sources": [{
            "resource_id": item["resource_id"], "filename": item["filename"],
            "locator": item["locator"], "relevance_score": item["relevance_score"]
        } for item in ranked]
    }
