from compliance_checker import ComplianceChecker

checker = ComplianceChecker()

test_cases = [
    ("No children allowed", 1),
    ("Adults only community", 1),
    ("No kids allowed", 1),
    ("No wheelchairs permitted", 1),
    ("White neighborhood", 1),
    ("Christian community", 1),
    ("Perfect for singles", 1),
    ("Beautiful three-bedroom home with a pool", 0),
    ("Recently renovated kitchen and spacious garden", 0),
    ("Two-bedroom home near shopping centers", 0),
    ("Property features a two-car garage", 0),
    ("Spacious home with mountain views", 0)
]

tp = fp = fn = tn = 0

for description, actual in test_cases:

    result = checker.check_listing(description)

    predicted = int(any(
        v["severity"] in ("error", "warning")
        for v in result["violations"]
    ))

    if actual == 1 and predicted == 1:
        tp += 1
    elif actual == 0 and predicted == 1:
        fp += 1
    elif actual == 1 and predicted == 0:
        fn += 1
    else:
        tn += 1

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0

print("\nFAIR HOUSING EVALUATION")
print("-----------------------")
print("True Positives:", tp)
print("False Positives:", fp)
print("False Negatives:", fn)
print("True Negatives:", tn)
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("Total Test Cases:", len(test_cases))
