from collections import Counter
from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

name_tags = Counter()

for record in records:
    if record["record_type"] != "INDI":
        continue

    for tag in record["tags"]:
        if tag["tag"] == "NAME":
            for child in tag["children"]:
                name_tags[child["tag"]] += 1

print("Tags found under NAME:")

for tag, count in name_tags.most_common():
    print(f"{tag}: {count}")