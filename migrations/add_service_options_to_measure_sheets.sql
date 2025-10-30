-- Migration: Add service options to measure_sheets table
-- Date: 2025-10-09
-- Description: Adds Lift/Scaffold, Pool Screen, Roof Access, and Finance fields to measure_sheets table
-- Note: These fields were moved from measure_lines to measure_sheets per team request

-- Add service option fields to measure_sheets table
ALTER TABLE measure_sheets 
ADD COLUMN lift_scaffold TINYINT DEFAULT 0,
ADD COLUMN pool_screen TINYINT DEFAULT 0,
ADD COLUMN roof_access TINYINT DEFAULT 0,
ADD COLUMN finance TINYINT DEFAULT 0;

-- Add comments for documentation
ALTER TABLE measure_sheets 
COMMENT = 'Measure sheets table with service options (Lift/Scaffold, Pool Screen, Roof Access, Finance)';
