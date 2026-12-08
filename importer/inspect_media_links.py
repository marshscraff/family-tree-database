
from importer.gedcom_parser import parse_gedcom
from collections import Counter

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

reference_counts = Counter()
examples = {}

def inspect_tags(tags, path, record_id):
    for tag in tags:
        current_path = path + [tag["tag"]]

        if tag["tag"] == "OBJE":
            key = " > ".join(path)
            reference_counts[key] += 1

            if key not in examples:
                examples[key] = (
                    record_id,
                    tag["value"]
                )

        inspect_tags(
            tag["children"],
            current_path,
            record_id
        )


for record in records:
    if record["record_type"] in ("INDI", "FAM"):
        inspect_tags(
            record["tags"],
            [],
            record["record_id"]
        )


print("Media references by parent path:")

for path, count in reference_counts.most_common():
    print(f"{path}: {count}")
    print(f"  Example: {examples[path]}")
