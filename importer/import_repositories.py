
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)


def get_tag_value(record, tag_name):
    for tag in record["tags"]:
        if tag["tag"] == tag_name:
            return tag["value"]

    return None


def import_repositories():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT gedcom_id FROM Repository"
        )

        existing_ids = {
            row[0] for row in cursor.fetchall()
        }

        imported = 0
        skipped = 0

        for record in records:
            if record["record_type"] != "REPO":
                continue

            gedcom_id = record["record_id"]

            if gedcom_id in existing_ids:
                skipped += 1
                continue

            name = get_tag_value(record, "NAME")
            address = get_tag_value(record, "ADDR")
            phone = get_tag_value(record, "PHON")

            cursor.execute(
                """
                INSERT INTO Repository (
                    gedcom_id,
                    name,
                    address,
                    phone
                )
                VALUES (%s, %s, %s, %s)
                """,
                (gedcom_id, name, address, phone)
            )

            existing_ids.add(gedcom_id)
            imported += 1

        connection.commit()

        print("Repository import completed.")
        print("Repositories imported:", imported)
        print("Existing repositories skipped:", skipped)

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_repositories()
