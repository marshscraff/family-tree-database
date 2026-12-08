
USE family_tree;

-- Remove the old constraint requiring exactly one of
-- person_id, family_id, or event_id.
ALTER TABLE Citation
DROP CHECK citation_chk_1;

-- Allow citations to reference a specific name.
ALTER TABLE Citation
ADD COLUMN person_name_id INT NULL;

-- Connect the citation to PersonName.
ALTER TABLE Citation
ADD CONSTRAINT fk_citation_person_name
FOREIGN KEY (person_name_id)
REFERENCES PersonName(name_id);

-- Require exactly one citation owner.
ALTER TABLE Citation
ADD CONSTRAINT chk_citation_one_owner
CHECK (
    (person_id IS NOT NULL) +
    (family_id IS NOT NULL) +
    (event_id IS NOT NULL) +
    (person_name_id IS NOT NULL) = 1
);
