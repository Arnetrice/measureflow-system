-- Migration: Add missing tempered_glass fields for Specialty Doors
-- Date: 2026-01-19
-- Description: Adds spec_door_same_tempered_glass and default_spec_door_same_tempered_glass columns
--              to fix data corruption where tempered_glass values were being mixed up with other fields

-- Add the missing columns after privacy_glass fields (to keep specialty door fields together)
ALTER TABLE measure_sheets
ADD COLUMN spec_door_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER spec_door_same_privacy_glass,
ADD COLUMN default_spec_door_same_tempered_glass VARCHAR(255) AFTER spec_door_same_tempered_glass;

-- Verify the columns were added
SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'measure_sheets'
  AND COLUMN_NAME IN ('spec_door_same_tempered_glass', 'default_spec_door_same_tempered_glass')
ORDER BY ORDINAL_POSITION;
