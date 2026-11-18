from compliance_checker import ComplianceChecker

checker = ComplianceChecker()

test_listings = [
    "No children allowed in this beautiful home.",
    "Adults only community with a swimming pool.",
    "Perfect for singles looking for a quiet home.",
    "Beautiful three-bedroom home with renovated kitchen.",
    "White neighborhood with spacious properties.",
    "No wheelchairs permitted.",
    "Christian community near local shops."
]

for listing in test_listings:

    result = checker.check_listing(listing)

    print("\nListing:", listing)
    print("Compliant:", result["compliant"])
    print("Violations:", result["violations"])
