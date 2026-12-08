from collections import Counter
from importer.gedcom_parser import parse_gedcom


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

# Count the different types of records.
record_counts = Counter(
    record["record_type"] for record in records
)

print("Total records:", len(records))
print("\nRecord types:")

for record_type, count in record_counts.items():
    print(record_type, count)


# Count top-level tags within individual records.
tag_counts = Counter()

for record in records:
    for tag in record["tags"]:
        tag_counts[tag["tag"]] += 1

print("\nTop-level tags:")
for tag, count in tag_counts.most_common(15):
    print(tag, count)


# Check whether nested tags were parsed.
nested_count = sum(
    len(tag["children"])
    for record in records
    for tag in record["tags"]
)

print("\nNested tags found:", nested_count)

def show_structure(tags, indent=0):
    for tag in tags:
        print(" " * indent + tag["tag"])

        show_structure(
            tag["children"],
            indent + 2
        )


# Display tag names only, without personal information.
for record_type in ("INDI", "FAM"):
    record = next(
        r for r in records
        if r["record_type"] == record_type
    )

    print(f"\n{record_type} record structure:")
    show_structure(record["tags"])