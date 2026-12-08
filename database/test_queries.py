from database.queries import get_all_people

people = get_all_people()

for person in people:
    print(person)