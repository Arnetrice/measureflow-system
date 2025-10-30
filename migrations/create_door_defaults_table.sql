-- Migration: Create door_defaults table
-- Date: 2024-01-XX
-- Description: Add DoorDefaults support to STH_ERP_V2

CREATE TABLE IF NOT EXISTS door_defaults (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL UNIQUE,
    same_frame_color BOOLEAN DEFAULT NULL,
    same_vendor BOOLEAN DEFAULT NULL,
    same_door_type BOOLEAN DEFAULT NULL,
    same_hinge_side BOOLEAN DEFAULT NULL,
    same_threshold_type BOOLEAN DEFAULT NULL,
    same_weather_stripping BOOLEAN DEFAULT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign key constraint
    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    
    -- Indexes for performance
    INDEX idx_measure_sheet_id (measure_sheet_id),
    INDEX idx_is_deleted (is_deleted)
);

-- Add comments for documentation
ALTER TABLE door_defaults 
COMMENT = 'Stores door-level defaults for measure sheets (same frame color, vendor, door type, etc.)'; 