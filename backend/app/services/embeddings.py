import json
from ..config import settings

def embed_texts(texts: list[str]) -> list[list[float] | None]:
    if not settings.gemini_api_key or not texts:
        return [None for _ in texts]
    try:
        from google import genai
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.embed_content(
            model=settings.gemini_embedding_model,
            contents=texts
        )
        vectors = []
        for item in response.embeddings:
            values = getattr(item, "values", None)
            vectors.append([float(value) for value in values] if values else None)
        if len(vectors) != len(texts):
            return [None for _ in texts]
        return vectors
    except Exception:
        # Embeddings are an enhancement, not a blocker for document upload.
        return [None for _ in texts]

def embed_query(text: str) -> list[float] | None:
    result = embed_texts([text])
    return result[0] if result else None

def serialize_embedding(vector: list[float] | None) -> str | None:
    return json.dumps(vector) if vector else None
