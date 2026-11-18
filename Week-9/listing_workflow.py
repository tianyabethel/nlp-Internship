from compliance_checker import ComplianceChecker


def submit_listing(description):

    checker = ComplianceChecker()

    result = checker.check_listing(description)

    print("\nLISTING SUBMISSION RESULTS")
    print("--------------------------")
    print("Status:", result["status"])

    for violation in result["violations"]:
        print(
            violation["severity"].upper(),
            "-",
            violation["message"]
        )

    if result["status"] == "blocked":
        print("\nListing cannot proceed until flagged language is addressed.")

    elif result["status"] == "review_required":
        print("\nHuman review required before publication.")

    else:
        print("\nNo matching phrases detected. Continue normal review.")

    return result


if __name__ == "__main__":

    description = input("Enter property listing description: ")

    submit_listing(description)
