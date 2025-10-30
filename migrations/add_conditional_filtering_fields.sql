-- Migration: Add conditional filtering fields to measure_sheets table
-- Date: 2024-01-XX
-- Description: Adds contains_windows and contains_doors boolean fields to control UI visibility

-- Add the new columns to the measure_sheets table
ALTER TABLE measure_sheets 
ADD COLUMN contains_windows BOOLEAN DEFAULT TRUE,
ADD COLUMN contains_doors BOOLEAN DEFAULT TRUE;

-- Update existing records to have default values
UPDATE measure_sheets 
SET contains_windows = TRUE, contains_doors = TRUE 
WHERE contains_windows IS NULL OR contains_doors IS NULL;

-- Add comments to document the purpose of these fields
COMMENT ON COLUMN measure_sheets.contains_windows IS 'Controls whether the measure sheet contains windows. Used for UI conditional visibility.';
COMMENT ON COLUMN measure_sheets.contains_doors IS 'Controls whether the measure sheet contains doors. Used for UI conditional visibility.'; 