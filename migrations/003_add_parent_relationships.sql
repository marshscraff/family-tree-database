-- Migration 003
-- Add parent-child relationship details.

USE family_tree;

ALTER TABLE FamilyMember
ADD COLUMN father_relationship VARCHAR(50),
ADD COLUMN mother_relationship VARCHAR(50);