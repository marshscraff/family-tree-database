from collections import Counter
from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

relationship_counts = Counter()
relationship_values = Counter()

total_children = 0

for record in records:
    if record["record_type"] != "FAM":
        continue

    for tag in record["tags"]:
        if tag["tag"] != "CHIL":
            continue

        total_children += 1

        for nested in tag["children"]:
            relationship_counts[nested["tag"]] += 1

            if nested["tag"] in ("_FREL", "_MREL"):
                relationship_values[
                    (nested["tag"], nested["value"])
                ] += 1

print("Total child references:", total_children)

print("\nNested child tags:")
for tag, count in relationship_counts.items():
    print(f"{tag}: {count}")

print("\nParent relationship values:")
for (tag, value), count in relationship_values.items():
    print(f"{tag} = {value}: {count}")