
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)


def get_child_value(tag, child_name):
    for child in tag["children"]:
        if child["tag"] == child_name:
            return child["value"]

    return None


def import_families():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Build a lookup from GEDCOM person IDs to database IDs.
        cursor.execute(
            "SELECT person_id, gedcom_id FROM Person"
        )

        people = {
            gedcom_id: person_id
            for person_id, gedcom_id in cursor.fetchall()
        }

        # Find families already imported.
        cursor.execute(
            "SELECT gedcom_id FROM Family"
        )

        existing_families = {
            row[0] for row in cursor.fetchall()
        }

        imported_families = 0
        imported_members = 0
        skipped_references = 0

        for record in records:
            if record["record_type"] != "FAM":
                continue

            gedcom_family_id = record["record_id"]

            if gedcom_family_id in existing_families:
                continue

            # Create the family.
            cursor.execute(
                """
                INSERT INTO Family (gedcom_id)
                VALUES (%s)
                """,
                (gedcom_family_id,)
            )

            family_id = cursor.lastrowid
            imported_families += 1

            # Process spouses and children.
            for tag in record["tags"]:

                if tag["tag"] in ("HUSB", "WIFE", "CHIL"):
                    gedcom_person_id = tag["value"]

                    if gedcom_person_id not in people:
                        skipped_references += 1
                        continue

                    person_id = people[gedcom_person_id]

                    father_relationship = None
                    mother_relationship = None

                    if tag["tag"] == "CHIL":
                        father_relationship = get_child_value(
                            tag, "_FREL"
                        )

                        mother_relationship = get_child_value(
                            tag, "_MREL"
                        )

                    role = "CHILD" if tag["tag"] == "CHIL" else tag["tag"]

                    cursor.execute(
                    """
                    INSERT INTO FamilyMember (
                        family_id,
                        person_id,
                        role,
                        father_relationship,
                        mother_relationship
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        family_id,
                        person_id,
                        role,
                        father_relationship,
                        mother_relationship
                    )
                )

                    imported_members += 1

            existing_families.add(gedcom_family_id)

        connection.commit()

        print("Family import completed.")
        print("Families imported:", imported_families)
        print("Family members imported:", imported_members)
        print("Unresolved person references:", skipped_references)

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_families()
