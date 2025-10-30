-- Migration: Add missing columns to measure_lines table
-- Date: 2024-01-XX
-- Description: Adds all missing columns for comprehensive line item data

-- Core Line Item Fields
ALTER TABLE measure_lines 
ADD COLUMN floor INT DEFAULT 1,
ADD COLUMN size_code VARCHAR(255),
ADD COLUMN rough_width DECIMAL(10,2),
ADD COLUMN rough_height DECIMAL(10,2),
ADD COLUMN leg_height DECIMAL(10,2);

-- Product Specifications
ALTER TABLE measure_lines 
ADD COLUMN cutdown_required TINYINT DEFAULT 0,
ADD COLUMN cutdown_height DECIMAL(10,2),
ADD COLUMN unit_type VARCHAR(255),
ADD COLUMN frame_type VARCHAR(255),
ADD COLUMN frame_color VARCHAR(255),
ADD COLUMN glass_type VARCHAR(255),
ADD COLUMN glass_rating VARCHAR(255),
ADD COLUMN glass_color VARCHAR(255),
ADD COLUMN privacy_glass TINYINT DEFAULT 0;

-- Grid and Hardware
ALTER TABLE measure_lines 
ADD COLUMN grid_type VARCHAR(255),
ADD COLUMN grid_vertical_qty INT DEFAULT 0,
ADD COLUMN grid_horizontal_qty INT DEFAULT 0,
ADD COLUMN hardware_finish VARCHAR(255),
ADD COLUMN door_finish VARCHAR(255),
ADD COLUMN bore_preparation VARCHAR(255);

-- Installation and Trim
ALTER TABLE measure_lines 
ADD COLUMN wocd VARCHAR(255),
ADD COLUMN mulled TINYINT DEFAULT 0,
ADD COLUMN fin_flange VARCHAR(255),
ADD COLUMN int_trim VARCHAR(255),
ADD COLUMN ext_trim VARCHAR(255),
ADD COLUMN ext_casing_pattern VARCHAR(255);

-- Construction Details
ALTER TABLE measure_lines 
ADD COLUMN drywall TINYINT DEFAULT 0,
ADD COLUMN stucco TINYINT DEFAULT 0,
ADD COLUMN lift_scaf TINYINT DEFAULT 0,
ADD COLUMN pool_screen TINYINT DEFAULT 0,
ADD COLUMN roof_access VARCHAR(255),
ADD COLUMN manufacturer VARCHAR(255);

-- Add comments for documentation
ALTER TABLE measure_lines 
COMMENT = 'Comprehensive measure lines table with all product specifications and installation details'; 