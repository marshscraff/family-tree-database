from database.queries import get_person_events

events = get_person_events(1071)

for event in events:
    print(event)
