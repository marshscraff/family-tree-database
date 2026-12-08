-- Family Tree Database
-- Initial Database Migration
-- Creates the foundational tables for storing genealogy data.

USE family_tree;

CREATE TABLE Person (
    person_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender CHAR(1),
    birth_date VARCHAR(50),
    death_date VARCHAR(50)
);

CREATE TABLE Place (
    place_id INT AUTO_INCREMENT PRIMARY KEY,
    place_name VARCHAR(255) NOT NULL
);

CREATE TABLE Family (
    family_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    marriage_date VARCHAR(50),
    marriage_place_id INT,

    FOREIGN KEY (marriage_place_id)
        REFERENCES Place(place_id)
);

CREATE TABLE FamilyMember (
    family_id INT NOT NULL,
    person_id INT NOT NULL,
    role VARCHAR(20) NOT NULL,

    PRIMARY KEY (family_id, person_id),

    FOREIGN KEY (family_id)
        REFERENCES Family(family_id),

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id),

    CHECK (role IN ('HUSB', 'WIFE', 'CHILD'))
);

CREATE TABLE LifeEvent (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    person_id INT,
    family_id INT,
    place_id INT,
    event_type VARCHAR(50) NOT NULL,
    event_date VARCHAR(50),

    FOREIGN KEY (person_id)
        REFERENCES Person(person_id),

    FOREIGN KEY (family_id)
        REFERENCES Family(family_id),

    FOREIGN KEY (place_id)
        REFERENCES Place(place_id),

    CHECK (person_id IS NOT NULL OR family_id IS NOT NULL)
);

CREATE TABLE Source (
    source_id INT AUTO_INCREMENT PRIMARY KEY,
    gedcom_id VARCHAR(20) UNIQUE,
    title VARCHAR(255),
    author VARCHAR(255),
    publication_date VARCHAR(50)
);

CREATE TABLE LifeEventSource (
    event_id INT NOT NULL,
    source_id INT NOT NULL,
    citation_detail TEXT,

    PRIMARY KEY (event_id, source_id),

    FOREIGN KEY (event_id)
        REFERENCES LifeEvent(event_id),

    FOREIGN KEY (source_id)
        REFERENCES Source(source_id)
);