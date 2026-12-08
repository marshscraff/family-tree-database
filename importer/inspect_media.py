from collections import Counter
from importer.gedcom_parser import parse_gedcom
from importer.gedcom_config import GEDCOM_FILE



records = parse_gedcom(GEDCOM_FILE)

counts = Counter()

for record in records:
    if record["record_type"] == "OBJE":
        for tag in record["tags"]:
            counts[tag["tag"]] += 1

print("Media record tags:")

for tag, count in counts.most_common():
    print(f"{tag}: {count}")