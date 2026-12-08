from database.db_connection import get_connection


try:
    connection = get_connection()

    if connection.is_connected():
        print("Successfully connected to MySQL!")
        print("Database:", connection.database)

    connection.close()

except Exception as error:
    print("Connection failed:")
    print(error)