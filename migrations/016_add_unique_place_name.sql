USE family_tree;

ALTER TABLE Place
ADD CONSTRAINT unique_place_name UNIQUE (place_name);
