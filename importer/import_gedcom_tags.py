
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)


def import_gedcom_tags():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    imported = 0

    try:
        # Start with an empty table so reruns cannot create duplicates.
        # Delete children before parents because of the self-referencing FK.
        cursor.execute(
            "DELETE FROM GedcomTag WHERE parent_tag_id IS NOT NULL"
        )
        cursor.execute("DELETE FROM GedcomTag")

        def insert_tags(tags, record_type, record_gedcom_id,
                        parent_tag_id=None):
            nonlocal imported

            for order, tag in enumerate(tags):
                cursor.execute(
                    """
                    INSERT INTO GedcomTag (
                        record_type,
                        record_gedcom_id,
                        tag_name,
                        tag_value,
                        parent_tag_id,
                        tag_order
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        record_type,
                        record_gedcom_id,
                        tag["tag"],
                        tag["value"],
                        parent_tag_id,
                        order
                    )
                )

                new_tag_id = cursor.lastrowid
                imported += 1

                # Import this tag's children beneath it.
                insert_tags(
                    tag["children"],
                    record_type,
                    record_gedcom_id,
                    new_tag_id
                )

        for record in records:
            insert_tags(
                record["tags"],
                record["record_type"],
                record["record_id"]
            )

        connection.commit()

        print("GEDCOM tag import completed.")
        print(f"Tags imported: {imported}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_gedcom_tags()
