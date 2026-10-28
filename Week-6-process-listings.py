import json
import re
import sys
from pathlib import Path
import mysql.connector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Week-3" / "scripts"))
from entity_extractor import EntityExtractor

OUT = ROOT / "data" / "processed" / "listing_signals.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

def find_terms(text, patterns):
    return [name for name, pattern in patterns.items()
            if re.search(pattern, text, re.I)]

amenity_patterns = {
    "pool": r"\bpool\b",
    "fireplace": r"\bfireplace\b",
    "garage": r"\bgarage\b",
    "granite countertops": r"\bgranite countertops?\b",
    "central air": r"\bcentral air\b",
    "walk-in closet": r"\bwalk[ -]in closet\b",
    "hardwood floors": r"\bhardwood floors?\b",
    "hot tub": r"\bhot tub\b",
    "balcony": r"\bbalcony\b",
    "patio": r"\bpatio\b",
    "deck": r"\bdeck\b",
}

condition_patterns = {
    "updated": r"\bupdated\b",
    "renovated": r"\brenovated\b",
    "remodeled": r"\bremodeled\b",
    "new construction": r"\bnew construction\b",
    "move-in ready": r"\bmove[ -]in ready\b",
    "well maintained": r"\bwell maintained\b",
    "fixer-upper": r"\bfixer[ -]upper\b",
    "needs work": r"\bneeds work\b",
}

financing_patterns = {
    "seller financing": r"\b(?:seller|owner) financing\b",
    "owner will carry": r"\bowner will carry\b",
    "assumable mortgage": r"\bassumable mortgage\b",
    "cash only": r"\bcash only\b",
    "FHA": r"\bFHA\b",
    "VA": r"\bVA financing\b",
}

location_patterns = {
    "waterfront": r"\bwaterfront\b",
    "lakefront": r"\blakefront\b",
    "lake view": r"\blake view\b",
    "mountain views": r"\bmountain views?\b",
    "near schools": r"\bnear (?:the )?schools?\b",
    "near shopping": r"\bnear (?:the )?shopping\b",
    "near parks": r"\bnear (?:the )?parks?\b",
    "gated community": r"\bgated community\b",
}

def main():
    conn = mysql.connector.connect(
        host="localhost", port=3307,
        user="root", password="password", database="rets"
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT L_ListingID, L_Remarks, PoolPrivateYN, FireplaceYN,
               GarageYN, PropertyCondition, InteriorFeatures,
               ListingTerms, View, CommunityFeatures
        FROM rets_property
    """)

    extractor = EntityExtractor()
    count = 0

    try:
        with OUT.open("w", encoding="utf-8") as output:
            output.write("[\n")
            first = True

            while True:
                rows = cursor.fetchmany(500)
                if not rows:
                    break

                for row in rows:
                    remarks = str(row.get("L_Remarks") or "")
                    entities = extractor.extract_all(remarks)
                    amenities = set(entities.get("amenities") or [])

                    for term in find_terms(remarks, amenity_patterns):
                        amenities.add(term)

                    for field, label in (
                        ("PoolPrivateYN", "pool"),
                        ("FireplaceYN", "fireplace"),
                        ("GarageYN", "garage"),
                    ):
                        if str(row.get(field) or "").strip().lower() in {
                            "y", "yes", "true", "1"
                        }:
                            amenities.add(label)

                    condition_text = " ".join(
                        str(row.get(k) or "")
                        for k in ("PropertyCondition", "InteriorFeatures", "L_Remarks")
                    )
                    financing_text = " ".join(
                        str(row.get(k) or "")
                        for k in ("ListingTerms", "L_Remarks")
                    )
                    location_text = " ".join(
                        str(row.get(k) or "")
                        for k in ("View", "CommunityFeatures", "L_Remarks")
                    )

                    record = {
                        "listing_id": row.get("L_ListingID"),
                        "entities": entities,
                        "amenities": sorted(amenities),
                        "condition_keywords": find_terms(condition_text, condition_patterns),
                        "financing_terms": find_terms(financing_text, financing_patterns),
                        "location_features": find_terms(location_text, location_patterns),
                        "keywords": sorted(set(re.findall(
                            r"\b[a-zA-Z]{3,}\b", remarks.lower()
                        ))),
                    }

                    if not first:
                        output.write(",\n")
                    json.dump(record, output, ensure_ascii=False, default=str)
                    first = False
                    count += 1

                    if count % 5000 == 0:
                        print(f"Processed {count} listings...")

            output.write("\n]\n")

    finally:
        cursor.close()
        conn.close()

    print(f"Finished: {count} listings processed.")
    print(f"Output: {OUT}")

if __name__ == "__main__":
    main()
