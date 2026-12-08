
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


def get_child_value(tag, child_name):
    for child in tag["children"]:
        if child["tag"] == child_name:
            return child["value"]

    return None


def import_citations():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # GEDCOM source IDs -> database source IDs.
        cursor.execute(
            "SELECT gedcom_id, source_id FROM Source"
        )
        source_map = {
            gedcom_id: source_id
            for gedcom_id, source_id in cursor.fetchall()
        }

        # GEDCOM person IDs -> database person IDs.
        cursor.execute(
            "SELECT gedcom_id, person_id FROM Person"
        )
        person_map = {
            gedcom_id: person_id
            for gedcom_id, person_id in cursor.fetchall()
        }

        # Preserve the original NAME order for each person.
        cursor.execute(
            """
            SELECT Person.gedcom_id, PersonName.name_id
            FROM Person
            JOIN PersonName
                ON Person.person_id = PersonName.person_id
            ORDER BY PersonName.name_id
            """
        )

        name_map = {}

        for gedcom_id, name_id in cursor.fetchall():
            name_map.setdefault(gedcom_id, []).append(name_id)

        # Synthetic GEDCOM event IDs -> database event IDs.
        cursor.execute(
            "SELECT gedcom_id, event_id FROM LifeEvent"
        )
        event_map = {
            gedcom_id: event_id
            for gedcom_id, event_id in cursor.fetchall()
            if gedcom_id is not None
        }

        # Find citations already imported.
        cursor.execute(
            "SELECT gedcom_key FROM Citation"
        )
        existing_keys = {
            row[0]
            for row in cursor.fetchall()
            if row[0] is not None
        }

        counts = {
            "person": 0,
            "name": 0,
            "individual_event": 0,
            "family_event": 0
        }

        imported = 0
        duplicates = 0
        missing_source = 0
        missing_target = 0

        def save_citation(
            citation_tag,
            gedcom_key,
            category,
            owner_column,
            owner_id
        ):
            nonlocal imported
            nonlocal duplicates
            nonlocal missing_source
            nonlocal missing_target

            if gedcom_key in existing_keys:
                duplicates += 1
                return

            source_gedcom_id = citation_tag["value"]

            if not source_gedcom_id:
                missing_source += 1
                return

            source_id = source_map.get(source_gedcom_id)

            if source_id is None:
                missing_source += 1
                return

            if owner_id is None:
                missing_target += 1
                return

            page = get_child_value(citation_tag, "PAGE")

            columns = [
                "source_id",
                owner_column,
                "page",
                "gedcom_key"
            ]

            values = [
                source_id,
                owner_id,
                page,
                gedcom_key
            ]

            placeholders = ", ".join(["%s"] * len(values))

            cursor.execute(
                f"""
                INSERT INTO Citation ({", ".join(columns)})
                VALUES ({placeholders})
                """,
                values
            )

            existing_keys.add(gedcom_key)
            counts[category] += 1
            imported += 1

        for record in records:
            record_type = record["record_type"]
            record_id = record["record_id"]

            if record_type == "INDI":

                person_id = person_map.get(record_id)
                name_ids = name_map.get(record_id, [])

                name_index = 0
                event_index = 0

                for tag_index, tag in enumerate(record["tags"]):

                    tag_type = tag["tag"]

                    # Citations attached directly to a person.
                    if tag_type == "SOUR":
                        save_citation(
                            tag,
                            f"INDI:{record_id}:T{tag_index}",
                            "person",
                            "person_id",
                            person_id
                        )

                    # Citations attached to a particular name.
                    elif tag_type == "NAME":
                        name_id = (
                            name_ids[name_index]
                            if name_index < len(name_ids)
                            else None
                        )

                        name_index += 1

                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "SOUR":
                                save_citation(
                                    child,
                                    (
                                        f"INDI:{record_id}:"
                                        f"T{tag_index}:C{child_index}"
                                    ),
                                    "name",
                                    "person_name_id",
                                    name_id
                                )

                    # Citations attached to individual life events.
                    elif tag_type in INDIVIDUAL_EVENT_TAGS:
                        event_index += 1

                        event_gedcom_id = (
                            f"{record_id}-{event_index}"
                        )

                        event_id = event_map.get(event_gedcom_id)

                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "SOUR":
                                save_citation(
                                    child,
                                    (
                                        f"INDI:{record_id}:"
                                        f"T{tag_index}:C{child_index}"
                                    ),
                                    "individual_event",
                                    "event_id",
                                    event_id
                                )

            elif record_type == "FAM":

                event_index = 0

                for tag_index, tag in enumerate(record["tags"]):

                    if tag["tag"] not in FAMILY_EVENT_TAGS:
                        continue

                    event_index += 1

                    event_gedcom_id = (
                        f"{record_id}-{event_index}"
                    )

                    event_id = event_map.get(event_gedcom_id)

                    for child_index, child in enumerate(
                        tag["children"]
                    ):
                        if child["tag"] == "SOUR":
                            save_citation(
                                child,
                                (
                                    f"FAM:{record_id}:"
                                    f"T{tag_index}:C{child_index}"
                                ),
                                "family_event",
                                "event_id",
                                event_id
                            )

        connection.commit()

        print("Citation import completed.")
        print(f"New citations imported: {imported}")
        print(f"Duplicate citations skipped: {duplicates}")
        print(f"Citations without valid sources: {missing_source}")
        print(f"Citations without valid targets: {missing_target}")

        print("\nImported by category:")

        for category, count in counts.items():
            print(f"{category}: {count}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_citations()
