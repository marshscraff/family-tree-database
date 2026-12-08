
from importer.gedcom_parser import parse_gedcom


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

EVENT_TAGS = {
    "BIRT", "DEAT", "RESI", "EVEN", "BURI",
    "BAPM", "CHR", "PROB", "FACT", "ADOP", "MILT"
}

FAMILY_EVENT_TAGS = {"MARR", "DIV"}

records = parse_gedcom(GEDCOM_FILE)

counts = {
    "person": 0,
    "name": 0,
    "individual_event": 0,
    "family_event": 0
}

source_refs = set()
missing_source_refs = 0
longest_page = 0


def inspect_citation(tag, category):
    global missing_source_refs, longest_page

    counts[category] += 1

    if tag["value"]:
        source_refs.add(tag["value"])
    else:
        missing_source_refs += 1

    for child in tag["children"]:
        if child["tag"] == "PAGE" and child["value"]:
            longest_page = max(longest_page, len(child["value"]))


for record in records:

    if record["record_type"] == "INDI":

        for tag in record["tags"]:

            if tag["tag"] == "SOUR":
                inspect_citation(tag, "person")

            elif tag["tag"] == "NAME":
                for child in tag["children"]:
                    if child["tag"] == "SOUR":
                        inspect_citation(child, "name")

            elif tag["tag"] in EVENT_TAGS:
                for child in tag["children"]:
                    if child["tag"] == "SOUR":
                        inspect_citation(child, "individual_event")

    elif record["record_type"] == "FAM":

        for tag in record["tags"]:

            if tag["tag"] in FAMILY_EVENT_TAGS:
                for child in tag["children"]:
                    if child["tag"] == "SOUR":
                        inspect_citation(child, "family_event")


print("Citation counts:")

for category, count in counts.items():
    print(f"{category}: {count}")

print("\nTotal citations:", sum(counts.values()))
print("Unique source references:", len(source_refs))
print("Citations without source references:", missing_source_refs)
print("Longest PAGE value:", longest_page, "characters")
