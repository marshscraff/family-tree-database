
# Family Tree Database

A database-driven genealogy application that imports family history data, stores people and relationships in a relational database, and allows users to explore and visualize family trees.

## Features

- Import genealogy data from GEDCOM files
- Store people, names, families, and relationships in MySQL
- Track life events, sources, citations, notes, and media
- Browse individual person profiles
- Explore family relationships through an interactive family tree
- View family statistics and historical trends
- Display geocoded family history locations on a map

## Technologies

- Python
- Flask
- MySQL
- HTML, CSS, and JavaScript
- D3.js
- Leaflet
- Geopy


## Database Design

The database uses a relational structure designed around Third Normal Form (3NF) to reduce data redundancy and maintain data integrity.

The schema contains 17 tables:

- Person and PersonName
- Family and FamilyMember
- LifeEvent and Place
- Source, Repository, SourceRepository, and Citation
- Note and NoteLink
- MediaObject, PersonMedia, LifeEventMedia, and CitationMedia
- GedcomTag

Database schema changes are organized into numbered SQL migration files in the `migrations/` directory.


## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/marshscraff/family-tree-database.git
cd family-tree-database
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root by copying `.env.example`.

Configure your local MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=family_tree
```

The application uses the included sample GEDCOM file by default:

`sample_data/sample_family.ged`

To import a different GEDCOM file, add its local path to `.env`:

```env
GEDCOM_FILE=C:/path/to/your/family_tree.ged
```

Keep `.env` and personal GEDCOM files private. Do not commit them to GitHub.

### 5. Create the MySQL database

Create a database named `family_tree` in MySQL.

Open each SQL migration file in MySQL Workbench and execute them in numerical order, starting with 001 and ending with the latest migration. Execute each migration before opening the next one.

The migrations create the database tables and update the schema.

### 6. Import GEDCOM data

The repository includes a fictional sample family tree for testing.

Run the following commands from the project root, in this order:

```powershell
python -m importer.import_gedcom_tags
python -m importer.import_people
python -m importer.import_families
python -m importer.import_repositories
python -m importer.import_sources
python -m importer.import_media
python -m importer.import_individual_events
python -m importer.import_family_events
python -m importer.import_notes
python -m importer.import_citations
python -m importer.import_person_media
python -m importer.import_media_links
```

These importers populate the database with people, relationships, events, sources, citations, notes, and media references.

Run the import process against a newly created database. The GEDCOM tag importer clears and rebuilds the `GedcomTag` table.

### 7. Run the application

```powershell
python -m flask --app app.app run --debug
```

Open the application in your browser:

`http://127.0.0.1:5000`

Press `Ctrl+C` in the terminal to stop the development server.
