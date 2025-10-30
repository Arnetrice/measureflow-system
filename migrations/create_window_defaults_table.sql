-- Migration: Create window_defaults table
-- Date: 2024-01-XX
-- Description: Add WindowDefaults support to STH_ERP_V2

CREATE TABLE IF NOT EXISTS window_defaults (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL UNIQUE,
    same_frame_color BOOLEAN DEFAULT NULL,
    same_vendor BOOLEAN DEFAULT NULL,
    same_glass_color BOOLEAN DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign key constraint
    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    
    -- Index for performance
    INDEX idx_measure_sheet_id (measure_sheet_id)
);

-- Add comments for documentation
ALTER TABLE window_defaults 
COMMENT = 'Stores window-level defaults for measure sheets (same frame color, vendor, glass color)'; 