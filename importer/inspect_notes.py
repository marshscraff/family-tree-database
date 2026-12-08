
from importer.gedcom_parser import parse_gedcom
from collections import Counter


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

notes_by_record = Counter()
notes_by_parent = Counter()
note_formats = Counter()
child_tags = Counter()
top_level_note_records = 0


def inspect_tags(tags, record_type, parent_tag=None):
    for tag in tags:
        if tag["tag"] == "NOTE":
            notes_by_record[record_type] += 1
            notes_by_parent[
                (record_type, parent_tag or "TOP LEVEL")
            ] += 1

            value = tag["value"]

            if value is None:
                note_formats["Empty"] += 1
            elif value.startswith("@") and value.endswith("@"):
                note_formats["Reference"] += 1
            else:
                note_formats["Inline text"] += 1

            for child in tag["children"]:
                child_tags[child["tag"]] += 1

        inspect_tags(
            tag["children"],
            record_type,
            tag["tag"]
        )


for record in records:
    record_type = record["record_type"]

    if record_type == "NOTE":
        top_level_note_records += 1

    inspect_tags(record["tags"], record_type)


print("Notes by record type:")
for record_type, count in sorted(notes_by_record.items()):
    print(f"{record_type}: {count}")

print("\nNotes by parent tag:")
for (record_type, parent), count in sorted(notes_by_parent.items()):
    print(f"{record_type} / {parent}: {count}")

print("\nNote formats:")
for note_format, count in note_formats.items():
    print(f"{note_format}: {count}")

print("\nTags nested under NOTE:")
for tag, count in child_tags.items():
    print(f"{tag}: {count}")

print("\nTop-level NOTE records:", top_level_note_records)
