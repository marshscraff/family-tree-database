
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

INDIVIDUAL_EVENT_TAGS = {
    "BIRT", "DEAT", "RESI", "EVEN", "BURI",
    "BAPM", "CHR", "PROB", "FACT", "ADOP", "MILT"
}

FAMILY_EVENT_TAGS = {"MARR", "DIV"}


def reconstruct_note(note_tag):
    """Reconstruct inline note text, including CONT and CONC."""

    text = note_tag["value"] or ""

    for child in note_tag["children"]:
        if child["tag"] == "CONT":
            text += "\n" + (child["value"] or "")

        elif child["tag"] == "CONC":
            text += child["value"] or ""

    return text


def import_notes():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Build GEDCOM ID -> database ID maps.
        cursor.execute(
            "SELECT gedcom_id, person_id FROM Person"
        )
        person_map = dict(cursor.fetchall())

        cursor.execute(
            "SELECT gedcom_id, family_id FROM Family"
        )
        family_map = dict(cursor.fetchall())

        cursor.execute(
            "SELECT gedcom_id, source_id FROM Source"
        )
        source_map = dict(cursor.fetchall())

        cursor.execute(
            "SELECT gedcom_id, event_id FROM LifeEvent"
        )
        event_map = {
            gedcom_id: event_id
            for gedcom_id, event_id in cursor.fetchall()
            if gedcom_id is not None
        }

        # Existing note keys prevent duplicate imports.
        cursor.execute(
            "SELECT gedcom_id FROM Note"
        )
        existing_keys = {
            row[0] for row in cursor.fetchall()
            if row[0] is not None
        }

        imported = 0
        duplicates = 0
        missing_targets = 0

        def save_note(note_tag, key, owner_column, owner_id):
            nonlocal imported, duplicates, missing_targets

            if key in existing_keys:
                duplicates += 1
                return

            if owner_id is None:
                missing_targets += 1
                return

            note_text = reconstruct_note(note_tag)

            cursor.execute(
                """
                INSERT INTO Note (gedcom_id, note_text)
                VALUES (%s, %s)
                """,
                (key, note_text)
            )

            note_id = cursor.lastrowid

            cursor.execute(
                f"""
                INSERT INTO NoteLink (note_id, {owner_column})
                VALUES (%s, %s)
                """,
                (note_id, owner_id)
            )

            existing_keys.add(key)
            imported += 1

        for record in records:
            record_type = record["record_type"]
            record_id = record["record_id"]

            if record_type == "INDI":
                person_id = person_map.get(record_id)
                event_index = 0

                for tag_index, tag in enumerate(record["tags"]):

                    if tag["tag"] == "NOTE":
                        save_note(
                            tag,
                            f"INDI:{record_id}:T{tag_index}",
                            "person_id",
                            person_id
                        )

                    elif tag["tag"] in INDIVIDUAL_EVENT_TAGS:
                        event_index += 1

                        event_gedcom_id = (
                            f"{record_id}-{event_index}"
                        )
                        event_id = event_map.get(event_gedcom_id)

                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "NOTE":
                                save_note(
                                    child,
                                    (
                                        f"INDI:{record_id}:"
                                        f"T{tag_index}:C{child_index}"
                                    ),
                                    "event_id",
                                    event_id
                                )

            elif record_type == "FAM":
                family_id = family_map.get(record_id)
                event_index = 0

                for tag_index, tag in enumerate(record["tags"]):

                    if tag["tag"] == "NOTE":
                        save_note(
                            tag,
                            f"FAM:{record_id}:T{tag_index}",
                            "family_id",
                            family_id
                        )

                    elif tag["tag"] in FAMILY_EVENT_TAGS:
                        event_index += 1

                        event_gedcom_id = (
                            f"{record_id}-{event_index}"
                        )
                        event_id = event_map.get(event_gedcom_id)

                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "NOTE":
                                save_note(
                                    child,
                                    (
                                        f"FAM:{record_id}:"
                                        f"T{tag_index}:C{child_index}"
                                    ),
                                    "event_id",
                                    event_id
                                )

            elif record_type == "SOUR":
                source_id = source_map.get(record_id)

                for tag_index, tag in enumerate(record["tags"]):
                    if tag["tag"] == "NOTE":
                        save_note(
                            tag,
                            f"SOUR:{record_id}:T{tag_index}",
                            "source_id",
                            source_id
                        )

        connection.commit()

        print("Note import completed.")
        print(f"Notes imported: {imported}")
        print(f"Duplicate notes skipped: {duplicates}")
        print(f"Notes with missing targets: {missing_targets}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_notes()
