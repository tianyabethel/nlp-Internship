
from rouge_score import rouge_scorer

from listing_summarizer import ListingSummarizer

summarizer = ListingSummarizer()

examples = [
    {
        "remarks": "Beautiful home in Irvine. Features a swimming pool and spacious garden. Recently renovated kitchen.",
        "entities": {
            "bedrooms": 3,
            "bathrooms": 2,
            "price": 750000,
            "city": "Irvine"
        },
        "reference": "Three bedroom, two bathroom home in Irvine priced at $750000. Features a swimming pool and spacious garden."
    }
]

scorer = rouge_scorer.RougeScorer(
    ["rougeL"], use_stemmer=True
)

for example in examples:
    summary = summarizer.extractive_summary(
        example["remarks"],
        example["entities"]
    )

    scores = scorer.score(
        example["reference"],
        summary
    )

    print("Generated Summary:", summary)
    print("ROUGE-L F1:", round(scores["rougeL"].fmeasure, 4))
