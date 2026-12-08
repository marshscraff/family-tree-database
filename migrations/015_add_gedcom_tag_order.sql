USE family_tree;

ALTER TABLE GedcomTag
ADD COLUMN tag_order INT NOT NULL DEFAULT 0;