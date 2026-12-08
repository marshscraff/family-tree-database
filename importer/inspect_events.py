
from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

shown = 0

for record in records:
    if record["record_type"] != "FAM":
        continue

    for tag in record["tags"]:
        if tag["tag"] not in ("MARR", "DIV"):
            continue

        print("\nFamily:", record["record_id"])
        print("Event:", tag["tag"])
        print("Details:")

        for child in tag["children"]:
            print(f"  {child['tag']}: {child['value']}")

        shown += 1

        if shown == 10:
            break

    if shown == 10:
        break
