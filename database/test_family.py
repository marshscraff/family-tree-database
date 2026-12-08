from database.queries import get_family_members

print("John's family:")
for member in get_family_members(1):
    print(member["full_name"], "-", member["relationship_to_person"])

print("\nMichael's family:")
for member in get_family_members(3):
    print(member["full_name"], "-", member["relationship_to_person"])