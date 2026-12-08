
from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

shown = 0

for record in records:
    if record["record_type"] != "REPO":
        continue

    print("\nRepository:", record["record_id"])

    for tag in record["tags"]:
        print(f"  {tag['tag']}: {tag['value']}")

        for child in tag["children"]:
            print(f"    {child['tag']}: {child['value']}")

    shown += 1

    if shown == 5:
        break
