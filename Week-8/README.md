# Week 8: Listing Summarization

## Overview
This project generates concise summaries of real estate listings for search results and email alerts.

## Summarization
Built a ListingSummarizer class using an extractive approach with NLTK. It selects important sentences based on their position and mentions of property features.

Summaries include available:
- Bedrooms and bathrooms
- Price and location
- Property features

## Answerability Checker
Created an AnswerabilityChecker to determine whether a query can be answered before executing a search and whether the search returns meaningful results.

## Evaluation
Used ROUGE-L to evaluate generated summaries.

- ROUGE-L F1: 0.5714
- Greater than 0.40 target

## Testing
Created four unit tests covering summary generation, answerable queries, unanswerable queries, and empty search results.

All four tests passed.

## Limitations
- ROUGE evaluation currently uses one example.
