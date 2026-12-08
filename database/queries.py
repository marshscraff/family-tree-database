from database.db_connection import get_connection

def get_all_people():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.person_id,
            p.gedcom_id,
            pn.full_name,
            p.gender
        FROM Person p
        LEFT JOIN PersonName pn
            ON p.person_id = pn.person_id
            AND pn.is_primary = TRUE
        ORDER BY pn.full_name;
    """

    cursor.execute(query)
    people = cursor.fetchall()

    cursor.close()
    connection.close()

    return people


def get_person_by_id(person_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.person_id,
            p.gedcom_id,
            p.gender,
            pn.full_name,

            (
                SELECT event_date
                FROM LifeEvent
                WHERE person_id = p.person_id
                  AND event_type = 'BIRT'
                ORDER BY event_id
                LIMIT 1
            ) AS birth_date,

            (
                SELECT event_date
                FROM LifeEvent
                WHERE person_id = p.person_id
                  AND event_type = 'DEAT'
                ORDER BY event_id
                LIMIT 1
            ) AS death_date

        FROM Person p
        LEFT JOIN PersonName pn
            ON p.person_id = pn.person_id
            AND pn.is_primary = TRUE
        WHERE p.person_id = %s;
    """

    cursor.execute(query, (person_id,))
    person = cursor.fetchone()

    cursor.close()
    connection.close()

    return person



def get_family_members(person_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.person_id,
            pn.full_name,
            p.gender,

            (
                SELECT event_date
                FROM LifeEvent
                WHERE person_id = p.person_id
                  AND event_type = 'BIRT'
                ORDER BY event_id
                LIMIT 1
            ) AS birth_date,

            (
                SELECT event_date
                FROM LifeEvent
                WHERE person_id = p.person_id
                  AND event_type = 'DEAT'
                ORDER BY event_id
                LIMIT 1
            ) AS death_date,

            fm.role AS person_role,
            related.role,
            related.father_relationship,
            related.mother_relationship,
            f.family_id,

            CASE
                WHEN fm.role = 'CHILD' AND related.role = 'CHILD'
                    THEN 'SIBLING'
                WHEN related.role = 'CHILD'
                    THEN 'CHILD'
                WHEN fm.role = 'CHILD'
                    THEN 'PARENT'
                ELSE 'SPOUSE'
            END AS relationship_to_person

        FROM FamilyMember fm
        JOIN Family f
            ON fm.family_id = f.family_id
        JOIN FamilyMember related
            ON related.family_id = f.family_id
        JOIN Person p
            ON p.person_id = related.person_id
        LEFT JOIN PersonName pn
            ON p.person_id = pn.person_id
            AND pn.is_primary = TRUE
        WHERE fm.person_id = %s
          AND related.person_id != %s
        ORDER BY related.role;
    """

    cursor.execute(query, (person_id, person_id))
    members = cursor.fetchall()

    cursor.close()
    connection.close()

    return members


def get_person_events(person_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            event_id,
            event_type,
            event_date,
            place.place_name
        FROM LifeEvent
        LEFT JOIN Place
            ON LifeEvent.place_id = Place.place_id
        WHERE person_id = %s
        ORDER BY event_date;
    """

    cursor.execute(query, (person_id,))
    events = cursor.fetchall()

    cursor.close()
    connection.close()

    return events

def get_overall_statistics():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            (SELECT COUNT(*) FROM Person) AS total_people,
            (SELECT COUNT(*) FROM Family) AS total_families,
            (SELECT COUNT(*) FROM LifeEvent) AS total_events,
            (SELECT COUNT(*) FROM Place) AS total_places,
            (SELECT COUNT(*) FROM Source) AS total_sources,
            (SELECT COUNT(*) FROM Citation) AS total_citations,
            (SELECT COUNT(*) FROM Note) AS total_notes,
            (SELECT COUNT(*) FROM MediaObject) AS total_media;
    """

    cursor.execute(query)
    statistics = cursor.fetchone()

    cursor.close()
    connection.close()

    return statistics

def get_gender_statistics():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            COALESCE(gender, 'Unknown') AS gender,
            COUNT(*) AS total
        FROM Person
        GROUP BY gender
        ORDER BY gender;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    return results

def get_birth_death_by_decade():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            event_type,
            FLOOR(
                CAST(REGEXP_SUBSTR(event_date, '[0-9]{4}') AS UNSIGNED) / 10
            ) * 10 AS decade,
            COUNT(*) AS total
        FROM LifeEvent
        WHERE event_type IN ('BIRT', 'DEAT')
            AND REGEXP_SUBSTR(event_date, '[0-9]{4}') IS NOT NULL
            AND CAST(REGEXP_SUBSTR(event_date, '[0-9]{4}') AS UNSIGNED)
                BETWEEN 1000 AND 2100
        GROUP BY event_type, decade
        ORDER BY decade, event_type;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    return results

def get_map_locations():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            p.place_id,
            p.place_name,
            CAST(p.latitude AS DOUBLE) AS latitude,
CAST(p.longitude AS DOUBLE) AS longitude,
            COUNT(le.event_id) AS event_count
        FROM Place p
        JOIN LifeEvent le
            ON p.place_id = le.place_id
        GROUP BY
            p.place_id,
            p.place_name,
            p.latitude,
            p.longitude
        ORDER BY event_count DESC;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    return results