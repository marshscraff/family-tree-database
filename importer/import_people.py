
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


def import_people(limit=None):
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    # Find people already imported.
    cursor.execute("SELECT gedcom_id FROM Person")

    existing_ids = {
        row[0] for row in cursor.fetchall()
    }

    imported = 0

    try:
        for record in records:
            if record["record_type"] != "INDI":
                continue

            person_id = record["record_id"]

            # Skip people already in the database.
            if person_id in existing_ids:
                continue

            if limit is not None and imported >= limit:
                break

            gender = None
            names = []

            for tag in record["tags"]:
                if tag["tag"] == "SEX":
                    gender = tag["value"]

                elif tag["tag"] == "NAME":
                    full_name = (tag["value"] or "").replace("/", "").strip()

                    names.append({
                        "full_name": full_name,
                        "given_name": get_child_value(tag, "GIVN"),
                        "surname": get_child_value(tag, "SURN")
                    })

            # Insert the person.
            cursor.execute(
                """
                INSERT INTO Person (gedcom_id, gender)
                VALUES (%s, %s)
                """,
                (person_id, gender)
            )

            database_person_id = cursor.lastrowid

            # Insert all of the person's names.
            for index, name in enumerate(names):
                cursor.execute(
                    """
                    INSERT INTO PersonName
                        (person_id, full_name, given_name, surname, is_primary)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        database_person_id,
                        name["full_name"],
                        name["given_name"],
                        name["surname"],
                        index == 0
                    )
                )

            existing_ids.add(person_id)
            imported += 1

        connection.commit()

        print(f"Successfully imported {imported} people.")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_people()
