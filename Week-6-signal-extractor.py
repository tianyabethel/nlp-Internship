import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "Week-3" / "scripts"))
from entity_extractor import EntityExtractor


class SignalExtractor:
    def __init__(self, taxonomy=None, entity_extractor=None):
        self.taxonomy = taxonomy or {}
        self.extractor = entity_extractor or EntityExtractor()

    def _match_amenities(self, text):
        found = self.extractor.extract_amenities(text)
        patterns = {
            "new": r"\bnew(?:ly built)?\b",
            "updated": r"\bupdated|renovated|remodeled\b",
            "seller financing": r"\bseller financing|owner financing\b",
            "lake view": r"\blake view|lakefront\b",
            "waterfront": r"\bwaterfront\b",
            "gated community": r"\bgated community\b",
        }
        for label, pattern in patterns.items():
            if re.search(pattern, text, re.I):
                found.append(label)
        return sorted(set(found))

    def _extract_condition(self, text):
        terms = ["updated", "renovated", "remodeled", "new", "needs work",
                 "fixer-upper", "move-in ready", "well maintained"]
        return [term for term in terms if re.search(
            r"\b" + re.escape(term) + r"\b", text, re.I
        )]

    def _extract_financing(self, text):
        terms = ["seller financing", "owner financing", "owner will carry",
                 "assumable mortgage", "cash only", "FHA", "VA"]
        return [term for term in terms if re.search(
            r"\b" + re.escape(term) + r"\b", text, re.I
        )]

    def _extract_location(self, text):
        terms = ["waterfront", "lakefront", "lake view", "mountain views",
                 "near schools", "near shopping", "near parks", "gated community"]
        return [term for term in terms if re.search(
            r"\b" + re.escape(term) + r"\b", text, re.I
        )]

    def extract_signals(self, listing_record):
        remarks = str(listing_record.get("L_Remarks") or "")
        return {
            "listing_id": listing_record.get("L_ListingID"),
            "entities": self.extractor.extract_all(remarks),
            "amenities": self._match_amenities(remarks),
            "condition_keywords": self._extract_condition(remarks),
            "financing_terms": self._extract_financing(remarks),
            "location_features": self._extract_location(remarks),
            "keywords": sorted(set(re.findall(r"\b[a-zA-Z]{3,}\b", remarks.lower()))),
        }


if __name__ == "__main__":
    extractor = SignalExtractor()
    example = {
        "L_ListingID": "EXAMPLE-1",
        "L_Remarks": "Updated home with a pool, fireplace, and seller financing. Near parks."
    }
    print(json.dumps(extractor.extract_signals(example), indent=2))
