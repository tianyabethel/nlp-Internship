import re


class EntityExtractor:

    def extract_bedrooms(self, text):
        if not text:
            return None

        patterns = [
            r"\b(\d+)\s*(?:[A-Za-z-]+\s+){0,2}(?:bedrooms?|beds?|br|bd)\b"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return int(match.group(1))

        return None

    def extract_bathrooms(self, text):
        if not text:
            return None

        pattern = r"\b(\d+(?:\.\d+)?)\s*(?:bathrooms?|baths?|ba)\b"
        match = re.search(pattern, text, re.I)

        if match:
            return float(match.group(1))

        return None

    def extract_price(self, text):
        if not text:
            return None

        # Require a dollar sign so square footage and bedroom counts
        # are not mistaken for prices.
        pattern = r"\$\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([km]?)\b"

        for match in re.finditer(pattern, text, re.I):
            following_text = text[match.end():match.end() + 25].lower()

            # Do not mistake a stated price reduction for the asking price.
            if re.match(r"\s*(?:reduction|reduced|off)", following_text):
                continue

            value = float(match.group(1).replace(",", ""))
            suffix = match.group(2).lower()

            if suffix == "k":
                value *= 1000
            elif suffix == "m":
                value *= 1000000

            return int(value)

        return None

    def extract_sqft(self, text):
        if not text:
            return None

        patterns = [
            r"\b([\d,]+)\s*(?:square feet|sq\.?\s*ft\.?|sqft|sf)\b"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.I)
            if match:
                return int(match.group(1).replace(",", ""))

        return None

    def extract_amenities(self, text):
        if not text:
            return []

        amenities = [
            "fireplace",
            "granite countertops",
            "garage",
            "central air",
            "walk-in closet",
            "hardwood floors",
            "pool",
            "hot tub",
            "balcony",
            "patio",
            "deck",
            "vaulted ceilings",
            "mountain views",
            "garden",
            "spa"
        ]

        found = []

        for amenity in amenities:
            if re.search(r"\b" + re.escape(amenity) + r"\b", text, re.I):
                found.append(amenity)

        return found

    def extract_all(self, text):
        return {
            "bedrooms": self.extract_bedrooms(text),
            "bathrooms": self.extract_bathrooms(text),
            "price": self.extract_price(text),
            "sqft": self.extract_sqft(text),
            "amenities": self.extract_amenities(text)
        }
