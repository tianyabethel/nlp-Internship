# Week 7: Search Query Intent Classification

## Overview
This project classifies real estate search queries into three categories:

- **Browsing:** General property searches.
- **Researching:** Queries asking for information or comparisons.
- **High-Intent Inquiry:** Queries expressing specific purchasing needs.

Classification is based only on the wording of the search query.

## Dataset
Created a manually labeled dataset of 210 queries:

- Browsing: 70
- Researching: 69
- High-Intent Inquiry: 71

## Model
Used TF-IDF to convert text into numerical features and Logistic Regression to classify queries.

The model also provides confidence scores and flags predictions below 0.60 as uncertain.

## Results
- Training queries: 168
- Testing queries: 42
- Accuracy: **92.86%**
- Assignment target: 80%

## Week 4 Integration
Integrated the classifier with the Week 4 QueryParser to extract property filters, including price, city, bedrooms, and amenities.

## Testing
Created six unit tests covering predictions, confidence scores, uncertainty flags, and Week 4 integration.

All six tests passed.

Run tests using:

```bash
python -m unittest test_intent_classifier.py -v
```

## Limitations
- The dataset is relatively small and manually labeled.
- Results are based on one test split and may not reflect real-world performance.
- Confidence scores are not calibrated.
- The Week 4 parser only recognizes configured cities and supported formats.
- The model identifies language-based intent, not actual buyer behavior.