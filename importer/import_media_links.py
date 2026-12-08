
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


def import_media_links():
    records = parse_gedcom(GEDCOM_FILE)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # GEDCOM media IDs -> database media IDs.
        cursor.execute(
            "SELECT gedcom_id, media_id FROM MediaObject"
        )
        media_map = dict(cursor.fetchall())

        # Synthetic event GEDCOM IDs -> database event IDs.
        cursor.execute(
            "SELECT gedcom_id, event_id FROM LifeEvent"
        )
        event_map = {
            gedcom_id: event_id
            for gedcom_id, event_id in cursor.fetchall()
            if gedcom_id is not None
        }

        # Original citation keys -> database citation IDs.
        cursor.execute(
            "SELECT gedcom_key, citation_id FROM Citation"
        )
        citation_map = dict(cursor.fetchall())

        event_links = 0
        citation_links = 0
        missing_media = 0
        missing_events = 0
        missing_citations = 0

        def link_event_media(media_tag, event_id):
            nonlocal event_links, missing_media, missing_events

            if event_id is None:
                missing_events += 1
                return

            media_id = media_map.get(media_tag["value"])

            if media_id is None:
                missing_media += 1
                return

            cursor.execute(
                """
                INSERT IGNORE INTO LifeEventMedia
                    (event_id, media_id)
                VALUES (%s, %s)
                """,
                (event_id, media_id)
            )

            event_links += cursor.rowcount

        def link_citation_media(citation_tag, citation_key):
            nonlocal citation_links
            nonlocal missing_media, missing_citations

            citation_id = citation_map.get(citation_key)

            for child in citation_tag["children"]:
                if child["tag"] != "OBJE":
                    continue

                media_id = media_map.get(child["value"])

                if media_id is None:
                    missing_media += 1
                    continue

                if citation_id is None:
                    missing_citations += 1
                    continue

                cursor.execute(
                    """
                    INSERT IGNORE INTO CitationMedia
                        (citation_id, media_id)
                    VALUES (%s, %s)
                    """,
                    (citation_id, media_id)
                )

                citation_links += cursor.rowcount

        for record in records:
            record_type = record["record_type"]
            record_id = record["record_id"]

            if record_type == "INDI":
                event_index = 0

                for tag_index, tag in enumerate(record["tags"]):
                    tag_type = tag["tag"]

                    # Citations attached directly to a person.
                    if tag_type == "SOUR":
                        citation_key = (
                            f"INDI:{record_id}:T{tag_index}"
                        )
                        link_citation_media(tag, citation_key)

                    # Citations attached to a name.
                    elif tag_type == "NAME":
                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "SOUR":
                                citation_key = (
                                    f"INDI:{record_id}:"
                                    f"T{tag_index}:C{child_index}"
                                )
                                link_citation_media(
                                    child, citation_key
                                )

                    # Individual life events.
                    elif tag_type in INDIVIDUAL_EVENT_TAGS:
                        event_index += 1

                        event_gedcom_id = (
                            f"{record_id}-{event_index}"
                        )

                        event_id = event_map.get(event_gedcom_id)

                        for child_index, child in enumerate(
                            tag["children"]
                        ):
                            if child["tag"] == "OBJE":
                                link_event_media(child, event_id)

                            elif child["tag"] == "SOUR":
                                citation_key = (
                                    f"INDI:{record_id}:"
                                    f"T{tag_index}:C{child_index}"
                                )
                                link_citation_media(
                                    child, citation_key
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
                        if child["tag"] == "OBJE":
                            link_event_media(child, event_id)

                        elif child["tag"] == "SOUR":
                            citation_key = (
                                f"FAM:{record_id}:"
                                f"T{tag_index}:C{child_index}"
                            )
                            link_citation_media(
                                child, citation_key
                            )

        connection.commit()

        print("Media relationship import completed.")
        print(f"Life event-media links created: {event_links}")
        print(f"Citation-media links created: {citation_links}")
        print(f"Missing media records: {missing_media}")
        print(f"Missing life events: {missing_events}")
        print(f"Missing citations: {missing_citations}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    import_media_links()
