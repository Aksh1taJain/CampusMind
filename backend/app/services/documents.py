from pathlib import Path
import re
import collections
import fitz
from pptx import Presentation

def extract_document(path: Path) -> list[dict]:
    """Return text blocks with stable human-readable source locations."""
    suffix = path.suffix.lower()
    blocks = []
    if suffix == ".pdf":
        with fitz.open(path) as document:
            for index, page in enumerate(document, 1):
                text = page.get_text("text").strip()
                if not text:
                    # OCR is optional because the Tesseract executable is a separate system dependency.
                    try:
                        import pytesseract
                        from PIL import Image
                        import io
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                        image = Image.open(io.BytesIO(pix.tobytes("png")))
                        text = pytesseract.image_to_string(image).strip()
                    except ImportError:
                        text = ""
                    except Exception as exc:
                        raise ValueError(
                            "This PDF appears to be scanned. Install Tesseract OCR and the "
                            "optional pytesseract/Pillow packages to process it."
                        ) from exc
                if text:
                    blocks.append({"locator": f"page {index}", "text": text})
    elif suffix == ".pptx":
        deck = Presentation(path)
        for number, slide in enumerate(deck.slides, 1):
            parts = []
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False) and shape.text.strip():
                    parts.append(shape.text.strip())
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        parts.append(" | ".join(cell.text.strip() for cell in row.cells))
            if parts:
                blocks.append({"locator": f"slide {number}", "text": "\n".join(parts)})
    elif suffix in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if text.strip():
            blocks.append({"locator": "document", "text": text})
    elif suffix == ".ppt":
        raise ValueError("Legacy .ppt is not supported yet. Save it as .pptx.")
    else:
        raise ValueError("Supported formats: PDF, PPTX, TXT and MD.")
    return blocks

def extract_text(path: Path) -> str:
    return "\n\n".join(f"[{block['locator']}]\n{block['text']}" for block in extract_document(path))

def split_into_chunks(blocks: list[dict], max_chars: int = 1400, overlap: int = 180) -> list[dict]:
    chunks = []
    for block in blocks:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", block["text"]) if p.strip()]
        current = ""
        part = 1
        for paragraph in paragraphs:
            if len(paragraph) > max_chars:
                if current:
                    chunks.append({"locator": block["locator"], "chunk_index": part, "text": current})
                    part += 1
                    current = ""
                start = 0
                while start < len(paragraph):
                    piece = paragraph[start:start + max_chars]
                    chunks.append({"locator": block["locator"], "chunk_index": part, "text": piece})
                    part += 1
                    start += max_chars - overlap
                continue
            if current and len(current) + len(paragraph) + 2 > max_chars:
                chunks.append({"locator": block["locator"], "chunk_index": part, "text": current})
                part += 1
                current = (current[-overlap:] + "\n" + paragraph) if overlap else paragraph
            else:
                current = (current + "\n" + paragraph).strip()
        if current:
            chunks.append({"locator": block["locator"], "chunk_index": part, "text": current})
    return chunks

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z0-9-]{1,}", text.lower())

def extract_topics(text: str, limit: int = 15) -> list[str]:
    stop = {"this","that","with","from","have","were","which","their","there","about","these","those",
            "using","into","then","than","when","where","what","will","your","also","such","each",
            "more","some","most","only","been","being","should","would","could","can","may","might",
            "shall","must","therefore","because","while","whereas","between","through","these",
            "page","slide","tutorial","assignment","lecture","chapter","section","question",
            "questions","formula","formulas","topic","topics","explain","compare","derive",
            "describe","discuss","define","calculate","write","show","prove","using","given",
            "following","consider","find","obtain","answer","solution","solutions","pizza","website","browser","embedded","objects","maximum","marks",
            "semester","technology","institute","jaypee","noida","scanned","oken",
            "possession","mobile","understanding","course","college","exam"}
    words = [w for w in tokenize(text) if w not in stop and len(w) > 3]
    counts = collections.Counter(words)
    # Bigram phrases are more useful as study topics than isolated frequent words.
    bigrams = collections.Counter(
        f"{a} {b}" for a, b in zip(words, words[1:])
        if a not in stop and b not in stop and a != b
    )
    ranked = [term for term, count in bigrams.most_common(limit) if count > 1]
    for term, count in counts.most_common(limit * 2):
        if len(ranked) >= limit:
            break
        if count >= 2 and term not in ranked:
            ranked.append(term)
    return ranked[:limit]

def extract_study_signals(blocks: list[dict]) -> dict:
    full_text = "\n".join(b["text"] for b in blocks)
    lines = [line.strip(" \t•*-") for line in full_text.splitlines() if line.strip()]

    # Group numbered questions with their wrapped lines and lettered subparts.
    # This works better on scanned exam papers where OCR drops question marks.
    question_starts = re.compile(r"^(?:Q\s*[a-z0-9]{1,2}|[0-9]{1,2})\s*[.):]", re.I)
    groups, current = [], []
    for line in lines:
        if question_starts.match(line):
            if current:
                groups.append(" ".join(current))
            current = [line]
        elif current:
            current.append(line)
    if current:
        groups.append(" ".join(current))

    questions = []
    for group in groups:
        clean = re.sub(r"^(?:Q\s*[a-z0-9]{1,2}|[0-9]{1,2})\s*[.):]\s*", "", group, flags=re.I)
        clean = re.sub(r"\s+", " ", clean).strip()
        # Avoid treating tiny OCR fragments and learning-outcome tables as questions.
        if len(clean) >= 35 and re.search(
            r"\b(determine|calculate|find|explain|describe|compare|consider|suppose|assume|what|how|why|which|would|compute|derive|briefly|implement|client|host|network|packet|video|bandwidth)\b",
            clean, re.I
        ):
            questions.append(clean[:1200])

    # Fallback for documents whose questions are unnumbered but end in a question mark.
    if not questions:
        for line in lines:
            if len(line) > 25 and line.endswith("?"):
                questions.append(line[:800])

    # Remove duplicate questions caused by repeated tutorial exercises or OCR duplication.
    deduped, seen = [], set()
    for question in questions:
        key = re.sub(r"[^a-z0-9]+", " ", question.lower()).strip()
        if key not in seen:
            seen.add(key)
            deduped.append(question)

    formulas = []
    for line in lines:
        if len(line) < 180 and re.search(r"(=|∑|∫|√|→|≤|≥|≈)", line) and re.search(r"[A-Za-z]", line):
            if line not in formulas:
                formulas.append(line[:300])
    return {"questions": deduped[:100], "formulas": formulas[:80], "topics": extract_topics(full_text)}
