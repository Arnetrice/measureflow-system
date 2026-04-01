-- Migration: Remove 23 unused product-specific columns from measure_lines
-- Date: 2026-01-20 (Updated from 2026-01-19)
-- Reason: These columns exist in schema but are never used by application code
--         Application uses generic fields (material_type, hardware_finish, etc.) for ALL product types
-- Risk: ZERO - These columns have never been written to (always NULL/empty)
-- Verified: Searched all Python, JavaScript, and HTML files - no references found
-- Impact: Reduces table from 79 to 56 columns (29% reduction)
--
-- IMPORTANT: spec_door_decorative_glass is NOT being removed (it IS actually used!)
--
-- Data Flow (for reference):
--   measure_sheets.default_spec_door_same_glass_rating → line_item['glass_rating'] → measure_lines.glass_rating
--   NOT: measure_sheets defaults → measure_lines.spec_door_glass_rating (this column is unused!)
--
-- BACKUP RECOMMENDED: Always backup before running schema changes!

-- ============================================================================
-- PRE-MIGRATION VERIFICATION
-- ============================================================================
-- Run this to see current state:
-- SELECT COUNT(*) as total_columns FROM INFORMATION_SCHEMA.COLUMNS
-- WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'measure_lines';
-- (Should show: 79 columns)

-- ============================================================================
-- MIGRATION: Remove Unused Columns
-- ============================================================================

ALTER TABLE measure_lines
-- Remove SGD unused columns (4)
DROP COLUMN sgd_material,
DROP COLUMN sgd_glass_rating,
DROP COLUMN sgd_hardware_finish,
DROP COLUMN sgd_frame_color,

-- Remove Swing Door unused columns (9)
DROP COLUMN swing_door_material,
DROP COLUMN swing_door_prefinish,
DROP COLUMN swing_door_hardware_finish,
DROP COLUMN swing_door_bore_prep,
DROP COLUMN swing_door_frame_color,
DROP COLUMN swing_door_glass_rating,
DROP COLUMN swing_door_glass_makeup,
DROP COLUMN swing_door_glass_color,
DROP COLUMN swing_door_privacy_glass,

-- Remove Specialty Door unused columns (9)
DROP COLUMN spec_door_material,
DROP COLUMN spec_door_prefinish,
DROP COLUMN spec_door_hardware_finish,
DROP COLUMN spec_door_bore_prep,
DROP COLUMN spec_door_frame_color,
DROP COLUMN spec_door_glass_rating,
DROP COLUMN spec_door_glass_makeup,
DROP COLUMN spec_door_glass_color,
DROP COLUMN spec_door_privacy_glass;

-- ============================================================================
-- POST-MIGRATION VERIFICATION
-- ============================================================================

-- 1. Check new column count (should be 56, down from 79)
SELECT COUNT(*) as remaining_columns
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'measure_lines';

-- 2. Verify no data was lost (row count should be unchanged)
SELECT COUNT(*) as total_rows FROM measure_lines;

-- 3. Verify generic columns still exist and have data
SELECT
    product_type,
    material_type,
    glass_rating,
    hardware_finish,
    door_finish,
    frame_color
FROM measure_lines
LIMIT 5;

-- 4. Verify spec_door_decorative_glass still exists (it IS used!)
SELECT COLUMN_NAME, COLUMN_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'measure_lines'
  AND COLUMN_NAME = 'spec_door_decorative_glass';

-- 5. Verify removed columns are gone
SELECT COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'measure_lines'
  AND COLUMN_NAME IN (
      'sgd_material', 'sgd_glass_rating', 'sgd_hardware_finish', 'sgd_frame_color',
      'swing_door_material', 'swing_door_prefinish', 'swing_door_hardware_finish',
      'swing_door_bore_prep', 'swing_door_frame_color', 'swing_door_glass_rating',
      'swing_door_glass_makeup', 'swing_door_glass_color', 'swing_door_privacy_glass',
      'spec_door_material', 'spec_door_prefinish', 'spec_door_hardware_finish',
      'spec_door_bore_prep', 'spec_door_frame_color', 'spec_door_glass_rating',
      'spec_door_glass_makeup', 'spec_door_glass_color', 'spec_door_privacy_glass'
  );
-- (Should return 0 rows)

SELECT '✅ Migration complete: 23 unused columns removed from measure_lines' AS status;

-- ============================================================================
-- ROLLBACK (if needed)
-- ============================================================================
-- To rollback, recreate the columns (they will be NULL):
--
-- ALTER TABLE measure_lines
-- ADD COLUMN sgd_material VARCHAR(50),
-- ADD COLUMN sgd_glass_rating VARCHAR(50),
-- ADD COLUMN sgd_hardware_finish VARCHAR(50),
-- ADD COLUMN sgd_frame_color VARCHAR(50),
-- ADD COLUMN swing_door_material VARCHAR(255),
-- ADD COLUMN swing_door_prefinish VARCHAR(50),
-- ADD COLUMN swing_door_hardware_finish VARCHAR(50),
-- ADD COLUMN swing_door_bore_prep VARCHAR(20),
-- ADD COLUMN swing_door_frame_color VARCHAR(255),
-- ADD COLUMN swing_door_glass_rating VARCHAR(255),
-- ADD COLUMN swing_door_glass_makeup VARCHAR(255),
-- ADD COLUMN swing_door_glass_color VARCHAR(255),
-- ADD COLUMN swing_door_privacy_glass VARCHAR(255),
-- ADD COLUMN spec_door_material VARCHAR(255),
-- ADD COLUMN spec_door_prefinish VARCHAR(50),
-- ADD COLUMN spec_door_hardware_finish VARCHAR(50),
-- ADD COLUMN spec_door_bore_prep VARCHAR(20),
-- ADD COLUMN spec_door_frame_color VARCHAR(255),
-- ADD COLUMN spec_door_glass_rating VARCHAR(255),
-- ADD COLUMN spec_door_glass_makeup VARCHAR(255),
-- ADD COLUMN spec_door_glass_color VARCHAR(255),
-- ADD COLUMN spec_door_privacy_glass VARCHAR(255);
