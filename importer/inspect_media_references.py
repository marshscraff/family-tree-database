from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

media_ids = {
    record["record_id"]
    for record in records
    if record["record_type"] == "OBJE"
}

referenced_ids = set()

for record in records:
    if record["record_type"] != "INDI":
        continue

    for tag in record["tags"]:
        if tag["tag"] == "OBJE" and tag["value"]:
            referenced_ids.add(tag["value"])

missing = referenced_ids - media_ids

print("Unique referenced media IDs:", len(referenced_ids))
print("Media records found:", len(referenced_ids & media_ids))
print("Missing media records:", len(missing))