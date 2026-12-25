from ..config import settings

def generate_text(prompt: str) -> str:
    if not settings.gemini_api_key:
        raise RuntimeError("Gemini is not configured. Add GEMINI_API_KEY to backend/.env.")
    try:
        from google import genai
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    except ImportError as exc:
        raise RuntimeError("Install the backend requirements to enable Gemini integration.") from exc
    except Exception as exc:
        raise RuntimeError(f"Gemini request failed: {type(exc).__name__}. Check the API key, quota and model configuration.") from exc
    if not response.text:
        raise RuntimeError("The AI provider returned an empty response.")
    return response.text
