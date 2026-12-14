"""Integration tests. Run with the original assessment PDF available."""
import unittest
from unittest.mock import patch

import rag
from assess import QUESTIONS


class ManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.collection = rag.index()

    def test_assessment(self):
        expected = [(12, "ERR_IMU_MAG_07"), (None, "[not found]"),
                    (29, "3.45 Volts per cell"), (44, "38 knots"), (None, "[not found]")]
        for question, (page, fragment) in zip(QUESTIONS, expected, strict=True):
            with self.subTest(question=question):
                result = rag.answer(question)
                if page is None:
                    self.assertEqual(result, {"answer": "[not found]", "sources": []})
                else:
                    self.assertEqual(result["sources"], [page])
                    self.assertIn(fragment, result["answer"])
                    docs = self.collection.get(where={"page": page})["documents"]
                    self.assertTrue(any(result["answer"] in doc for doc in docs))

    def test_index_reopens_without_reembedding(self):
        rag.index.cache_clear()
        with patch("rag.embed", side_effect=AssertionError("Document embeddings recomputed")):
            self.assertEqual(rag.index().count(), 149)

    def test_related_questions(self):
        self.assertIn("3.60", rag.answer("What is the Stage 1 low voltage warning?")["answer"])
        self.assertIn("3.30", rag.answer("Stage 3 critical auto-land?")["answer"])
        self.assertIn("RTK-GPS", rag.answer("What does solid green indicate?")["answer"])

    def test_absent(self):
        for question in ("", "Who invented the X9?", "9 rapid red flashes followed by 7 solid amber flashes"):
            self.assertEqual(rag.answer(question), {"answer": "[not found]", "sources": []})


if __name__ == "__main__":
    unittest.main()
