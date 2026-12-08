
USE family_tree;

ALTER TABLE LifeEvent
ADD COLUMN gedcom_id VARCHAR(50) UNIQUE;
