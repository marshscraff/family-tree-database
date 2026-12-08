
from importer.gedcom_parser import parse_gedcom
from database.db_connection import get_connection


GEDCOM_FILE = (
    r"C:\Users\fluff\OneDrive\Desktop\Scrafford Family Tree.ged"
)

records = parse_gedcom(GEDCOM_FILE)

gedcom_source_ids = {
    record["record_id"]
    for record in records
    if record["record_type"] == "SOUR"
}

connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT gedcom_id FROM Source")

database_source_ids = {
    row[0] for row in cursor.fetchall()
}

cursor.close()
connection.close()

missing = gedcom_source_ids - database_source_ids

print("GEDCOM source records:", len(gedcom_source_ids))
print("Database source records:", len(database_source_ids))
print("Missing source records:", len(missing))

if missing:
    print("\nMissing GEDCOM source IDs:")
    for source_id in sorted(missing):
        print(source_id)
else:
    print("\nAll GEDCOM source records are present.")
