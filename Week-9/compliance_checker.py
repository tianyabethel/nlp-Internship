import re


class ComplianceChecker:

    def __init__(self):

        self.patterns = {
            "familial": {
                "error": [
                    "no children",
                    "adults only",
                    "no kids allowed"
                ],
                "warning": [
                    "perfect for singles",
                    "ideal for singles"
                ]
            },
            "disability": {
                "error": [
                    "no wheelchairs",
                    "must be able-bodied"
                ],
                "warning": []
            },
            "race": {
                "error": [
                    "white neighborhood",
                    "white community"
                ],
                "warning": [
                    "ethnic neighborhood"
                ]
            },
            "religion": {
                "error": [
                    "christian community",
                    "jewish neighborhood"
                ],
                "warning": []
            }
        }

    def check_listing(self, text):

        violations = []
        text_lower = text.lower()

        for category, levels in self.patterns.items():
            for severity, patterns in levels.items():
                for pattern in patterns:

                    if re.search(
                        r"\b" + re.escape(pattern) + r"\b",
                        text_lower
                    ):
                        violations.append({
                            "category": category,
                            "pattern": pattern,
                            "severity": severity,
                            "message": f"Potential Fair Housing concern: {pattern}"
                        })

        errors = [v for v in violations if v["severity"] == "error"]
        warnings = [v for v in violations if v["severity"] == "warning"]

        if errors:
            status = "blocked"
        elif warnings:
            status = "review_required"
        else:
            status = "passed_screening"

        if not violations:
            violations.append({
                "category": "general",
                "pattern": None,
                "severity": "info",
                "message": "No matching phrases detected. Human review is still recommended."
            })

        return {
            "compliant": len(errors) == 0,
            "status": status,
            "violations": violations
        }
