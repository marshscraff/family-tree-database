USE family_tree;

ALTER TABLE Person
DROP COLUMN birth_date,
DROP COLUMN death_date;

-- Remove marriage information from Family.
-- Marriage will be stored as a LifeEvent instead.

ALTER TABLE Family
DROP FOREIGN KEY family_ibfk_1;

ALTER TABLE Family
DROP COLUMN marriage_place_id,
DROP COLUMN marriage_date;

-- Store multiple names for each person.

CREATE TABLE PersonName (
    name_id INT AUTO_INCREMENT PRIMARY KEY,
    person_id INT NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    given_name VARCHAR(150),
    surname VARCHAR(150),
    name_type VARCHAR(50),
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id)
        ON DELETE CASCADE
);

-- Names are now stored in PersonName.

ALTER TABLE Person
DROP COLUMN first_name,
DROP COLUMN last_name;

-- Store photographs and other multimedia objects.

CREATE TABLE MediaObject (
    media_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    file_path VARCHAR(500),
    title VARCHAR(255),
    media_format VARCHAR(50),
    media_type VARCHAR(50)
);

-- Connect people to multimedia objects.

CREATE TABLE PersonMedia (
    person_id INT NOT NULL,
    media_id INT NOT NULL,

    PRIMARY KEY (person_id, media_id),

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id)
        ON DELETE CASCADE,

    FOREIGN KEY (media_id)
        REFERENCES MediaObject(media_id)
        ON DELETE CASCADE
);

-- Store repositories that hold historical records.

CREATE TABLE Repository (
    repository_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    name VARCHAR(255),
    address TEXT,
    phone VARCHAR(50)
);

-- Connect sources to repositories.

CREATE TABLE SourceRepository (
    source_id INT NOT NULL,
    repository_id INT NOT NULL,

    PRIMARY KEY (source_id, repository_id),

    FOREIGN KEY (source_id)
        REFERENCES Source(source_id),

    FOREIGN KEY (repository_id)
        REFERENCES Repository(repository_id)
);

-- Store citations connecting genealogy records to sources.

CREATE TABLE Citation (
    citation_id INT AUTO_INCREMENT PRIMARY KEY,
    source_id INT NOT NULL,
    person_id INT,
    family_id INT,
    event_id INT,
    page VARCHAR(255),
    citation_text TEXT,

    FOREIGN KEY (source_id)
        REFERENCES Source(source_id),

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id),

    FOREIGN KEY (family_id)
        REFERENCES Family(family_id),

    FOREIGN KEY (event_id)
        REFERENCES LifeEvent(event_id),

    CHECK (
    (person_id IS NOT NULL) +
    (family_id IS NOT NULL) +
    (event_id IS NOT NULL) = 1
)
);

-- Store notes from GEDCOM records.

CREATE TABLE Note (
    note_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    note_text TEXT NOT NULL
);

-- Connect notes to people, families, and events.

-- Connect notes to people, families, and events.

CREATE TABLE NoteLink (
    note_link_id INT AUTO_INCREMENT PRIMARY KEY,
    note_id INT NOT NULL,
    person_id INT,
    family_id INT,
    event_id INT,

    FOREIGN KEY (note_id)
        REFERENCES Note(note_id)
        ON DELETE CASCADE,

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id),

    FOREIGN KEY (family_id)
        REFERENCES Family(family_id),

    FOREIGN KEY (event_id)
        REFERENCES LifeEvent(event_id),

    CHECK (
        (person_id IS NOT NULL) +
        (family_id IS NOT NULL) +
        (event_id IS NOT NULL) = 1
    )
);
-- Each event belongs to exactly one person or family.

ALTER TABLE LifeEvent
ADD CONSTRAINT chk_lifeevent_one_owner
CHECK (
    (person_id IS NOT NULL) +
    (family_id IS NOT NULL) = 1
);
-- Replace the original event-only citation relationship.

DROP TABLE LifeEventSource;