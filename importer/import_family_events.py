
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

EVENT_TAGS = {"MARR", "DIV"}


def get_child_value(tag, child_name):
    for child in tag["children"]:
        if child["tag"] == child_name:
            return child["value"]

    return None


def get_place_id(cursor, place_name):
    if not place_name:
        return None

    place_name = place_name.strip()

    if not place_name:
        return None

    cursor.execute(
        """
        INSERT IGNORE INTO Place (place_name)
        VALUES (%s)
        """,
        (place_name,)
    )

    cursor.execute(
        """
        SELECT place_id
        FROM Place
        WHERE place_name = %s
        """,
        (place_name,)
    )

    return cursor.fetchone()[0]


def import_family_events():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Map GEDCOM family IDs to database family IDs.
        cursor.execute(
            "SELECT family_id, gedcom_id FROM Family"
        )

        families = {
            gedcom_id: family_id
            for family_id, gedcom_id in cursor.fetchall()
        }

        imported = 0
        skipped = 0

        event_number_by_family = {}

        for record in records:
            if record["record_type"] != "FAM":
                continue

            family_gedcom_id = record["record_id"]

            if family_gedcom_id not in families:
                continue

            family_id = families[family_gedcom_id]

            for tag in record["tags"]:
                if tag["tag"] not in EVENT_TAGS:
                    continue

                event_number_by_family[family_gedcom_id] = (
                    event_number_by_family.get(family_gedcom_id, 0) + 1
                )

                event_number = event_number_by_family[family_gedcom_id]

                event_gedcom_id = (
                    f"{family_gedcom_id}-{event_number}"
                )

                cursor.execute(
                    """
                    SELECT event_id
                    FROM LifeEvent
                    WHERE gedcom_id = %s
                    """,
                    (event_gedcom_id,)
                )

                if cursor.fetchone():
                    skipped += 1
                    continue

                event_date = get_child_value(tag, "DATE")
                place_name = get_child_value(tag, "PLAC")

                place_id = get_place_id(cursor, place_name)

                cursor.execute(
                    """
                    INSERT INTO LifeEvent (
                        family_id,
                        event_type,
                        event_date,
                        place_id,
                        gedcom_id
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        family_id,
                        tag["tag"],
                        event_date,
                        place_id,
                        event_gedcom_id
                    )
                )

                imported += 1

        connection.commit()

        print("Family event import completed.")
        print("Events imported:", imported)
        print("Existing events skipped:", skipped)

        cursor.execute("SELECT COUNT(*) FROM Place")
        print("Total places in database:", cursor.fetchone()[0])

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_family_events()
