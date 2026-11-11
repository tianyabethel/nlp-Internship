
import unittest
import pandas as pd

from listing_summarizer import ListingSummarizer
from answerability_checker import AnswerabilityChecker
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Week-4"))
from query_parser import QueryParser


class TestWeek8(unittest.TestCase):

    def setUp(self):
        self.summarizer = ListingSummarizer()
        self.checker = AnswerabilityChecker(QueryParser())

    def test_summary(self):
        entities = {
            "bedrooms": 3,
            "bathrooms": 2,
            "price": 750000,
            "city": "Irvine"
        }

        remarks = (
            "Beautiful home in a quiet neighborhood. "
            "Features a swimming pool and spacious garden. "
            "Recently renovated kitchen."
        )

        summary = self.summarizer.extractive_summary(
            remarks, entities
        )

        self.assertIn("3 bedrooms", summary)
        self.assertIn("Irvine", summary)
        self.assertTrue(summary)

    def test_answerable_query(self):
        result, message = self.checker.check_pre_query(
            "3 bedroom homes in Irvine under 900k"
        )
        self.assertTrue(result)

    def test_unanswerable_query(self):
        result, message = self.checker.check_pre_query(
            "What is the weather today?"
        )
        self.assertFalse(result)

    def test_empty_results(self):
        result, message = self.checker.check_post_query(
            pd.DataFrame()
        )
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
