
import unittest

from query_intent_classifier import (
    QueryIntentClassifier,
    load_dataset
)


class TestQueryIntentClassifier(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        queries, labels = load_dataset()
        cls.classifier = QueryIntentClassifier()
        cls.classifier.train(queries, labels)

    def test_browsing_prediction(self):
        result = self.classifier.predict(
            "show me homes in Irvine"
        )
        self.assertEqual(result["intent"], "browsing")

    def test_researching_prediction(self):
        result = self.classifier.predict(
            "compare property taxes across Irvine neighborhoods"
        )
        self.assertEqual(result["intent"], "researching")

    def test_high_intent_prediction(self):
        result = self.classifier.predict(
    "3 bedrooms homes in Irvine under 900k with a pool"
)
        self.assertEqual(result["intent"], "high_intent_inquiry")

    def test_confidence_score(self):
        result = self.classifier.predict(
            "show me homes in Anaheim"
        )
        self.assertGreaterEqual(result["confidence"], 0)
        self.assertLessEqual(result["confidence"], 1)

    def test_uncertainty_flag(self):
        result = self.classifier.predict(
            "condos near UC Irvine with low HOA"
        )
        self.assertIsInstance(result["uncertain"], bool)

    def test_week4_parser_integration(self):
        result = self.classifier.predict(
            "3 bedroom homes in Irvine under 900k with a pool"
        )
        filters = result["parsed_filters"]

        self.assertEqual(filters["city"], "irvine")
        self.assertEqual(filters["price_max"], 900000)
        self.assertEqual(filters["bedrooms"], 3)
        self.assertIn("pool", filters["amenities"])


if __name__ == "__main__":
    unittest.main()
