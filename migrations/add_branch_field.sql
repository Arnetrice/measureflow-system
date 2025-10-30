-- Migration: Add Branch field to measure_sheets table
-- Purpose: Track which STH branch/location created the measure sheet
-- Date: 2025-10-29

-- Add branch column with default value to avoid breaking existing records
ALTER TABLE measure_sheets
ADD COLUMN branch VARCHAR(100) DEFAULT 'Tampa' AFTER version;

-- Update existing records to have the default branch
UPDATE measure_sheets
SET branch = 'Tampa'
WHERE branch IS NULL;

-- Add index for faster filtering/searching by branch
CREATE INDEX idx_measure_sheets_branch ON measure_sheets(branch);

-- Verify the change
SELECT 'Migration completed successfully. Branch column added to measure_sheets table.' AS status;
