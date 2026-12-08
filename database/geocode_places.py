
import time

from geopy.geocoders import Nominatim
from database.db_connection import get_connection


def geocode_places():
    geolocator = Nominatim(
        user_agent="family_tree_database_project"
    )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.place_id,
            p.place_name
        FROM Place p
        JOIN LifeEvent le
            ON p.place_id = le.place_id
        WHERE p.latitude IS NULL
           OR p.longitude IS NULL
        GROUP BY p.place_id, p.place_name
        ORDER BY COUNT(le.event_id) DESC
        LIMIT 40;
    """)

    places = cursor.fetchall()

    for place in places:
        try:
            print("Looking up:", place["place_name"])

            location = geolocator.geocode(
                place["place_name"],
                timeout=10
            )

            if location:
                cursor.execute("""
                    UPDATE Place
                    SET latitude = %s,
                        longitude = %s
                    WHERE place_id = %s;
                """, (
                    location.latitude,
                    location.longitude,
                    place["place_id"]
                ))

                connection.commit()

                print(
                    "Found:",
                    location.latitude,
                    location.longitude
                )
            else:
                print("No matching location found.")

        except Exception as error:
            print("Error:", error)

        time.sleep(1.1)

    cursor.close()
    connection.close()

    print("Geocoding finished.")


if __name__ == "__main__":
    geocode_places()
