from importer.gedcom_parser import parse_gedcom

GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

media_records = [
    record for record in records
    if record["record_type"] == "OBJE"
]

for record in media_records[:5]:
    print(f"\nMedia record: {record['record_id']}")

    for tag in record["tags"]:
        print(f"  {tag['tag']}: {tag['value']}")

        for child in tag["children"]:
            print(f"    {child['tag']}: {child['value']}")