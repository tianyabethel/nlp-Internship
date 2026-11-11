
class AnswerabilityChecker:

    def __init__(self, parser):
        self.parser = parser

        self.real_estate_keywords = [
            "house", "home", "bed", "bath", "property",
            "listing", "price", "sqft", "pool", "garage",
            "condo", "apartment"
        ]

    def check_pre_query(self, query):
        query_lower = query.lower()

        # Check whether this is a real estate question
        has_real_estate_terms = any(
            keyword in query_lower
            for keyword in self.real_estate_keywords
        )

        if not has_real_estate_terms:
            return False, "This does not appear to be a real estate question."

        # Check whether the parser recognizes property filters
        filters = self.parser.parse(query)

        if not filters:
            return False, "No supported property criteria were recognized."

        return True, "Query is answerable."

    def check_post_query(self, results_df):
        if results_df.empty:
            return False, "No listings match your criteria."

        if results_df.isnull().all().all():
            return False, "The query returned no meaningful data."

        return True, "Results found."
