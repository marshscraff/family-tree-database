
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

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure database credentials

Create a `.env` file in the project root using `.env.example` as a template.

Enter your local MySQL credentials in that file.

### 5. Create the database

Create a MySQL database named `family_tree`.

Run the numbered SQL migration files in the `migrations/` directory in order to create the database tables.

### 6. Import genealogy data

Place your GEDCOM file locally and use the Python scripts in the `importer/` directory to parse and import the data.

### 7. Run the application

```bash
python -m flask --app app.app run --debug
```

Open `http://127.0.0.1:5000` in your browser.
