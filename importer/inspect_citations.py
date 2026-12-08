
from importer.gedcom_parser import parse_gedcom


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

family_citations = 0
event_citations = 0

for record in records:
    if record["record_type"] != "FAM":
        continue

    for tag in record["tags"]:
        if tag["tag"] == "SOUR":
            family_citations += 1
            print(
                "\nFamily citation:",
                record["record_id"],
                "Source:",
                tag["value"]
            )

        if tag["tag"] in {"MARR", "DIV"}:
            for child in tag["children"]:
                if child["tag"] == "SOUR":
                    event_citations += 1
                    print(
                        "\nEvent citation:",
                        record["record_id"],
                        tag["tag"],
                        "Source:",
                        child["value"]
                    )

print("\nTotal direct family citations:", family_citations)
print("Total family event citations:", event_citations)
