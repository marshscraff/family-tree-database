USE family_tree;

ALTER TABLE Citation
ADD COLUMN gedcom_key VARCHAR(100) UNIQUE;