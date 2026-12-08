USE family_tree;

CREATE TABLE CitationMedia (
    citation_id INT NOT NULL,
    media_id INT NOT NULL,

    PRIMARY KEY (citation_id, media_id),

    FOREIGN KEY (citation_id)
        REFERENCES Citation(citation_id),

    FOREIGN KEY (media_id)
        REFERENCES MediaObject(media_id)
);

CREATE TABLE LifeEventMedia (
    event_id INT NOT NULL,
    media_id INT NOT NULL,

    PRIMARY KEY (event_id, media_id),

    FOREIGN KEY (event_id)
        REFERENCES LifeEvent(event_id),

    FOREIGN KEY (media_id)
        REFERENCES MediaObject(media_id)
);