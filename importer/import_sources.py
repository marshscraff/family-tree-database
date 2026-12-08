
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


def import_sources():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Build a lookup of imported repositories.
        cursor.execute(
            "SELECT repository_id, gedcom_id FROM Repository"
        )

        repositories = {
            gedcom_id: repository_id
            for repository_id, gedcom_id in cursor.fetchall()
        }

        # Find sources already imported.
        cursor.execute(
            "SELECT gedcom_id FROM Source"
        )

        existing_ids = {
            row[0] for row in cursor.fetchall()
        }

        imported = 0
        skipped = 0
        linked_repositories = 0
        missing_repositories = 0

        for record in records:
            if record["record_type"] != "SOUR":
                continue

            gedcom_id = record["record_id"]

            if gedcom_id in existing_ids:
                skipped += 1
                continue

            title = get_tag_value(record, "TITL")
            author = get_tag_value(record, "AUTH")
            publication = get_tag_value(record, "PUBL")

            cursor.execute(
                """
                INSERT INTO Source (
                    gedcom_id,
                    title,
                    author,
                    publication_date
                )
                VALUES (%s, %s, %s, %s)
                """,
                (gedcom_id, title, author, publication)
            )

            source_id = cursor.lastrowid

            # Connect the source to its repository.
            for tag in record["tags"]:
                if tag["tag"] != "REPO":
                    continue

                repository_gedcom_id = tag["value"]

                if repository_gedcom_id not in repositories:
                    missing_repositories += 1
                    continue

                repository_id = repositories[repository_gedcom_id]

                cursor.execute(
                    """
                    INSERT IGNORE INTO SourceRepository (
                        source_id,
                        repository_id
                    )
                    VALUES (%s, %s)
                    """,
                    (source_id, repository_id)
                )

                linked_repositories += 1

            existing_ids.add(gedcom_id)
            imported += 1

        connection.commit()

        print("Source import completed.")
        print("Sources imported:", imported)
        print("Existing sources skipped:", skipped)
        print("Repository links created:", linked_repositories)
        print("Missing repository references:", missing_repositories)

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_sources()
