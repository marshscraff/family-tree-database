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

source_media_ids = set()

for record in records:
    if record["record_type"] != "INDI":
        continue

    for tag in record["tags"]:
        if tag["tag"] == "SOUR":
            for child in tag["children"]:
                if child["tag"] == "OBJE" and child["value"]:
                    source_media_ids.add(child["value"])

print("Unique source media references:", len(source_media_ids))
print("Matching media records:", len(source_media_ids & media_ids))
print("Missing media records:", len(source_media_ids - media_ids))