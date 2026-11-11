
import re
import nltk


class ListingSummarizer:

    def extractive_summary(self, remarks, entities, num_sentences=2):
        # Split listing remarks into sentences
        try:
            sentences = nltk.sent_tokenize(remarks)
        except LookupError:
            sentences = re.split(r'(?<=[.!?])\s+', remarks)

        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return self._listing_details(entities)

        # Score sentences based on useful property information
        scores = []

        features = [
            "pool", "garage", "fireplace", "garden",
            "balcony", "patio", "renovated", "hardwood",
            "granite", "mountain views", "central air"
        ]

        for i, sentence in enumerate(sentences):
            score = 0
            text = sentence.lower()

            if i == 0:
                score += 2

            for key in ["bedrooms", "bathrooms"]:
                value = entities.get(key)
                if value is not None and str(value) in text:
                    score += 1

            for feature in features:
                if feature in text:
                    score += 1

            scores.append((score, i, sentence))

        # Select the highest-scoring sentences
        top = sorted(scores, key=lambda x: x[0], reverse=True)
        selected = sorted(top[:num_sentences], key=lambda x: x[1])

        details = self._listing_details(entities)
        remarks_summary = " ".join(item[2] for item in selected)

        return f"{details} {remarks_summary}".strip()

    def _listing_details(self, entities):
        details = []

        if entities.get("bedrooms") is not None:
            details.append(f"{entities['bedrooms']} bedrooms")

        if entities.get("bathrooms") is not None:
            details.append(f"{entities['bathrooms']} bathrooms")

        if entities.get("price") is not None:
            details.append(f"priced at ${entities['price']:,}")

        if entities.get("city"):
            details.append(f"located in {entities['city']}")

        return "This property has " + ", ".join(details) + "." if details else ""
