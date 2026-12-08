USE family_tree;

-- Add source ownership to NoteLink.
ALTER TABLE NoteLink
ADD COLUMN source_id INT NULL;

-- Connect notes to Source.
ALTER TABLE NoteLink
ADD CONSTRAINT fk_notelink_source
FOREIGN KEY (source_id)
REFERENCES Source(source_id);

-- Replace the old three-owner constraint.
ALTER TABLE NoteLink
DROP CHECK noteLink_chk_1;

-- Require exactly one owner.
ALTER TABLE NoteLink
ADD CONSTRAINT chk_notelink_one_owner
CHECK (
    (person_id IS NOT NULL) +
    (family_id IS NOT NULL) +
    (event_id IS NOT NULL) +
    (source_id IS NOT NULL) = 1
);