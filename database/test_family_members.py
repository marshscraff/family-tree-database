from database.queries import get_family_members

members = get_family_members(1071)

for member in members:
    print(member["full_name"], "-", member["relationship_to_person"])
