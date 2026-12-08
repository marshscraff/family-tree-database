
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)


def import_person_media():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Map GEDCOM person IDs to database person IDs.
        cursor.execute("SELECT person_id, gedcom_id FROM Person")
        people = {
            gedcom_id: person_id
            for person_id, gedcom_id in cursor.fetchall()
        }

        # Map GEDCOM media IDs to database media IDs.
        cursor.execute("SELECT media_id, gedcom_id FROM MediaObject")
        media = {
            gedcom_id: media_id
            for media_id, gedcom_id in cursor.fetchall()
        }

        links_processed = 0
        missing_people = 0
        missing_media = 0

        for record in records:
            if record["record_type"] != "INDI":
                continue

            person_gedcom_id = record["record_id"]
            person_id = people.get(person_gedcom_id)

            if person_id is None:
                missing_people += 1
                continue

            for tag in record["tags"]:
                if tag["tag"] != "OBJE":
                    continue

                media_gedcom_id = tag["value"]
                media_id = media.get(media_gedcom_id)

                if media_id is None:
                    missing_media += 1
                    continue

                is_primary = any(
                    child["tag"] == "_PRIM"
                    and child["value"] == "Y"
                    for child in tag["children"]
                )

                cursor.execute(
                    """
                    INSERT INTO PersonMedia
                        (person_id, media_id, is_primary)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        is_primary = VALUES(is_primary)
                    """,
                    (person_id, media_id, is_primary)
                )

                links_processed += 1

        connection.commit()

        print("Person-media import completed.")
        print(f"Media references processed: {links_processed}")
        print(f"Missing people: {missing_people}")
        print(f"Missing media records: {missing_media}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_person_media()
