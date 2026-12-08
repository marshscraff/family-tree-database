
from flask import Flask, render_template, jsonify

from database.queries import (
    get_all_people,
    get_person_by_id,
    get_family_members,
    get_person_events,
    get_overall_statistics,
    get_gender_statistics,
    get_birth_death_by_decade,
    get_map_locations
)

app = Flask(__name__)


@app.route("/")
def home():
    people = get_all_people()
    return render_template("index.html", people=people)

@app.route("/statistics")
def statistics():
    stats = get_overall_statistics()
    gender_stats = get_gender_statistics()
    decade_stats = get_birth_death_by_decade()
    map_locations = get_map_locations()

    return render_template(
        "statistics.html",
        stats=stats,
        gender_stats=gender_stats,
        decade_stats=decade_stats,
        map_locations=map_locations
    )
@app.route("/person/<int:person_id>")
def person_profile(person_id):
    person = get_person_by_id(person_id)

    if person is None:
        return "Person not found", 404

    family_members = get_family_members(person_id)
    events = get_person_events(person_id)

    return render_template(
        "person.html",
        person=person,
        family_members=family_members,
        events=events
    )


@app.route("/api/person/<int:person_id>")
def person_family_api(person_id):
    person = get_person_by_id(person_id)

    if person is None:
        return jsonify({"error": "Person not found"}), 404

    relatives = get_family_members(person_id)

    families = {}

    for relative in relatives:
        family_id = relative["family_id"]

        if family_id not in families:
            families[family_id] = {
                "family_id": family_id,
                "person_role": relative["person_role"],
                "person": person,
                "members": []
            }

        families[family_id]["members"].append(relative)

    return jsonify({
    "person": person,
    "relatives": relatives,
    "families": list(families.values())
})


if __name__ == "__main__":
    app.run(debug=True)
