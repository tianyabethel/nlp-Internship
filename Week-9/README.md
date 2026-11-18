# Week 9 – Fair Housing Compliance

## Overview
Implemented a Python-based Fair Housing compliance checker to identify potentially discriminatory language in real estate property descriptions before publication.

## Implementation

Created a ComplianceChecker class with:
- Pattern matching for potentially discriminatory phrases.
- Detection categories for familial status, disability, race, and religion.
- Three severity levels: error, warning, and info.
- Listing submission workflow to screen descriptions before publication.

## Testing

Created test_compliance.py to test flagged and neutral property descriptions.

Created test_metrics.py to evaluate detection performance.

Results on the 12-example test set:

| Metric | Result |
|---|---:|
| True Positives | 7 |
| False Positives | 0 |
| False Negatives | 0 |
| True Negatives | 5 |
| Precision | 100% |
| Recall | 100% |

These results apply to the constructed test set and do not establish real-world detection performance.

## Listing Submission Workflow

The listing_workflow.py script checks descriptions before publication.

- Error: Blocks submission for review and correction.
- Warning: Requires human review.
- Info: Indicates no matching phrases were detected.

## Fair Housing Guidelines

The federal Fair Housing Act protects people from housing discrimination based on:
- Race
- Color
- National origin
- Religion
- Sex
- Familial status
- Disability

The checker provides an initial screening tool. Flagged language requires human review, and the absence of flags does not guarantee legal compliance.

## Project Files

- compliance_checker.py
- test_compliance.py
- test_metrics.py
- listing_workflow.py
- README.md
