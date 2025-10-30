-- Migration: Drop redundant door_config column
-- Date: 2024-01-XX
-- Description: Removes the door_config column as it has been replaced by unit_type

-- Drop the redundant door_config column
ALTER TABLE measure_lines 
DROP COLUMN door_config;
