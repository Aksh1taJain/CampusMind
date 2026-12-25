import unittest
from datetime import date, timedelta

from app.services.documents import extract_study_signals, split_into_chunks, extract_topics
from app.services.retrieval import rank_chunks
from app.agents.planning import build_plan


class DocumentIntelligenceTests(unittest.TestCase):
    def test_question_and_formula_extraction(self):
        blocks = [{"locator": "page 2", "text": (
            "1. Explain scaled dot product attention?\n"
            "2. Compare RNN and LSTM?\n"
            "Formula: Attention(Q,K,V) = softmax(QK^T / sqrt(d_k))V"
        )}]
        signals = extract_study_signals(blocks)
        self.assertGreaterEqual(len(signals["questions"]), 2)
        self.assertTrue(any("=" in item for item in signals["formulas"]))

    def test_chunking_preserves_locator(self):
        blocks = [{"locator": "page 4", "text": "A paragraph about attention.\n\n" + ("Transformer attention " * 150)}]
        chunks = split_into_chunks(blocks, max_chars=250, overlap=30)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(item["locator"] == "page 4" for item in chunks))

    def test_topic_extraction_returns_content_terms(self):
        topics = extract_topics("attention mechanisms attention mechanisms recurrent neural networks recurrent neural networks")
        self.assertTrue(any("attention" in item for item in topics))

    def test_retrieval_ranks_relevant_chunk(self):
        chunks = [
            {"resource_id": 1, "filename": "lecture.pdf", "locator": "page 1",
             "content": "Convolutional neural networks use filters for image processing."},
            {"resource_id": 2, "filename": "attention.pdf", "locator": "page 5",
             "content": "Scaled dot product attention uses queries keys and values in transformers."}
        ]
        ranked = rank_chunks("Explain scaled dot product attention", chunks)
        self.assertEqual(ranked[0]["resource_id"], 2)


class PlanningAgentTests(unittest.TestCase):
    def test_exam_proximity_uses_course_evidence(self):
        result = build_plan({
            "subject": "Deep Learning for NLP",
            "exam_date": date.today() + timedelta(days=1),
            "available_minutes": 90,
            "tutorial_questions": [{"resource_id": 1, "question": "Explain attention?"}],
            "assignment_tasks": [{"resource_id": 2, "task": "Implement LSTM?"}],
            "pyq_topics": [{"resource_id": 3, "topic": "attention"}],
            "formulas": ["Attention(Q,K,V)=..."],
            "weak_topics": ["attention"],
            "syllabus_topics": [],
            "mode": "auto"
        })
        self.assertEqual(result["mode"], "exam_proximity")
        self.assertGreaterEqual(len(result["tasks"]), 4)
        self.assertLessEqual(result["planned_minutes"], 90)

    def test_past_exam_date_is_rejected(self):
        with self.assertRaises(ValueError):
            build_plan({
                "subject": "Networks", "exam_date": date.today() - timedelta(days=1),
                "available_minutes": 60, "tutorial_questions": [], "assignment_tasks": [],
                "pyq_topics": [], "formulas": [], "weak_topics": [],
                "syllabus_topics": [], "mode": "auto"
            })


if __name__ == "__main__":
    unittest.main()
