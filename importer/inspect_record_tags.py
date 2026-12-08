from collections import Counter
from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

for record_type in ("INDI", "FAM"):
    counts = Counter()

    for record in records:
        if record["record_type"] == record_type:
            for tag in record["tags"]:
                counts[tag["tag"]] += 1

    print(f"\n{record_type} tags:")

    for tag, count in counts.most_common():
        print(f"{tag}: {count}")