
import csv
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Locate the Week 4 query parser
PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEEK4_PATH = PROJECT_ROOT / "Week-4"

sys.path.insert(0, str(WEEK4_PATH))
from query_parser import QueryParser


class QueryIntentClassifier:

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            ngram_range=(1, 2),
            stop_words="english"
        )

        self.model = LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )

        self.labels = [
            "browsing",
            "researching",
            "high_intent_inquiry"
        ]

        self.query_parser = QueryParser()
        self.is_trained = False

    def train(self, queries, labels):
        X = self.vectorizer.fit_transform(queries)
        self.model.fit(X, labels)
        self.is_trained = True

    def predict(self, query):
        if not self.is_trained:
            raise RuntimeError("Train the classifier before predicting.")

        X = self.vectorizer.transform([query])
        probabilities = self.model.predict_proba(X)[0]

        best_index = probabilities.argmax()
        intent = self.model.classes_[best_index]
        confidence = float(probabilities[best_index])

        return {
            "intent": intent,
            "confidence": round(confidence, 4),
            "uncertain": confidence < 0.60,
            "parsed_filters": self.query_parser.parse(query)
        }


def load_dataset():
    data_path = Path(__file__).parent / "data" / "labeled_queries.csv"

    queries = []
    labels = []

    with data_path.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            queries.append(row["query"])
            labels.append(row["intent"])

    return queries, labels


def evaluate_model():
    queries, labels = load_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        queries,
        labels,
        test_size=0.20,
        random_state=42,
        stratify=labels
    )

    classifier = QueryIntentClassifier()
    classifier.train(X_train, y_train)

    predictions = [
        classifier.predict(query)["intent"]
        for query in X_test
    ]

    accuracy = accuracy_score(y_test, predictions)

    print("\nWEEK 7 MODEL EVALUATION")
    print("=" * 40)
    print(f"Total queries: {len(queries)}")
    print(f"Training queries: {len(X_train)}")
    print(f"Testing queries: {len(X_test)}")
    print(f"Accuracy: {accuracy:.2%}")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    print("Confusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=classifier.model.classes_
    ))

    print("\n80% Accuracy Target:", "MET" if accuracy >= 0.80 else "NOT MET")

    return classifier


if __name__ == "__main__":
    classifier = evaluate_model()

    examples = [
        "show me homes in San Diego",
        "condos near UC Irvine with low HOA",
        "move-in ready homes in Irvine under 900k"
    ]

    print("\nSAMPLE PREDICTIONS")
    print("=" * 40)

    for query in examples:
        result = classifier.predict(query)
        print(f"\nQuery: {query}")
        print(f"Intent: {result['intent']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Uncertain: {result['uncertain']}")
        print(f"Parsed filters: {result['parsed_filters']}")
