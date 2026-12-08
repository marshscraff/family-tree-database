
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


def import_media():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT gedcom_id FROM MediaObject")

    existing_ids = {
        row[0] for row in cursor.fetchall()
    }

    imported = 0

    try:
        for record in records:
            if record["record_type"] != "OBJE":
                continue

            gedcom_id = record["record_id"]

            if gedcom_id in existing_ids:
                continue

            title = None
            media_format = None

            for tag in record["tags"]:
                if tag["tag"] == "FILE":
                    media_format = get_child_value(tag, "FORM")
                    title = get_child_value(tag, "TITL")

            cursor.execute(
                """
                INSERT INTO MediaObject
                    (gedcom_id, file_path, title, media_format)
                VALUES (%s, %s, %s, %s)
                """,
                (gedcom_id, None, title, media_format)
            )

            existing_ids.add(gedcom_id)
            imported += 1

        connection.commit()

        print(f"Media import completed.")
        print(f"Media records imported: {imported}")
        print(f"Existing media records skipped: "
              f"{len(existing_ids) - imported}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_media()
