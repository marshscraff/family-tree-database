USE family_tree;

ALTER TABLE GedcomTag
MODIFY COLUMN record_gedcom_id VARCHAR(20) NULL;