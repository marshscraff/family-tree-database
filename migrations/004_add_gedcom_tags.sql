USE family_tree;

CREATE TABLE GedcomTag (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    record_type VARCHAR(20) NOT NULL,
    record_gedcom_id VARCHAR(20) NOT NULL,
    tag_name VARCHAR(50) NOT NULL,
    tag_value TEXT,
    parent_tag_id INT,
    FOREIGN KEY (parent_tag_id)
        REFERENCES GedcomTag(tag_id)
);