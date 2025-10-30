-- Migration: Add missing Project Specifications columns to measure_sheets table
-- Date: 2024-01-XX
-- Description: Adds all missing columns for Project Specifications section

-- Window Defaults
ALTER TABLE measure_sheets 
ADD COLUMN default_window_type VARCHAR(255),
ADD COLUMN default_window_glass VARCHAR(255),
ADD COLUMN default_window_color VARCHAR(255),
ADD COLUMN default_window_installation VARCHAR(255);

-- Sliding Glass Door Defaults
ALTER TABLE measure_sheets 
ADD COLUMN default_door_type VARCHAR(255),
ADD COLUMN default_door_glass VARCHAR(255),
ADD COLUMN default_door_hardware VARCHAR(255),
ADD COLUMN default_door_color VARCHAR(255);

-- Swing Door Defaults
ALTER TABLE measure_sheets 
ADD COLUMN default_swing_door_prefinished VARCHAR(255),
ADD COLUMN default_swing_door_hardware VARCHAR(255),
ADD COLUMN default_swing_door_bore_prep VARCHAR(255);

-- Specialty Door Defaults
ALTER TABLE measure_sheets 
ADD COLUMN default_specialty_door_prefinished VARCHAR(255),
ADD COLUMN default_specialty_door_hardware VARCHAR(255),
ADD COLUMN default_specialty_door_bore_prep VARCHAR(255);

-- General Preferences
ALTER TABLE measure_sheets 
ADD COLUMN notes TEXT;

-- Add comments for documentation
ALTER TABLE measure_sheets 
COMMENT = 'Comprehensive measure sheets table with all Project Specifications support'; 