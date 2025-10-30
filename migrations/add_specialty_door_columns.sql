-- Migration: Add specialty door columns to measure_sheets table
-- Date: 2024-01-XX
-- Description: Adds specialty door columns for Project Specifications section

-- Note: Most specialty door columns already exist in the database
-- This migration is for reference only - no columns need to be added

-- Existing columns in measure_sheets table:
-- includes_spec_door TINYINT DEFAULT 0
-- spec_door_same_prefinish TINYINT DEFAULT 0  
-- default_spec_door_same_prefinish VARCHAR(255)
-- spec_door_same_hardware_finish TINYINT DEFAULT 0
-- default_spec_door_same_hardware_finish VARCHAR(255)
-- spec_door_same_bore_prep TINYINT DEFAULT 0
-- default_spec_door_same_bore_prep VARCHAR(255)

-- No ALTER TABLE statements needed - columns already exist
-- This file serves as documentation of the existing schema 