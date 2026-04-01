-- Migration: Add ALL Missing Default Fields
-- Created: 2025-01-XX
-- Description: Comprehensive migration to add ALL missing default fields to measure_sheets table
-- This ensures complete parity between form, database, and code

-- ============================================================================
-- WINDOWS: Add missing fields
-- ============================================================================
-- Note: window_same_tempered_glass already added in add_tempered_glass_20251117.sql
-- Adding: glass_makeup, glass_color, privacy_glass

ALTER TABLE measure_sheets
ADD COLUMN IF NOT EXISTS window_same_glass_makeup TINYINT(1) DEFAULT 0 AFTER default_window_same_glass_rating,
ADD COLUMN IF NOT EXISTS default_window_same_glass_makeup VARCHAR(255) AFTER window_same_glass_makeup,
ADD COLUMN IF NOT EXISTS window_same_glass_color TINYINT(1) DEFAULT 0 AFTER default_window_same_glass_makeup,
ADD COLUMN IF NOT EXISTS default_window_same_glass_color VARCHAR(255) AFTER window_same_glass_color,
ADD COLUMN IF NOT EXISTS window_same_privacy_glass TINYINT(1) DEFAULT 0 AFTER default_window_same_glass_color,
ADD COLUMN IF NOT EXISTS default_window_same_privacy_glass VARCHAR(255) AFTER window_same_privacy_glass;

-- ============================================================================
-- SLIDING GLASS DOOR (SGD): Add missing fields
-- ============================================================================
-- Note: sgd_same_tempered_glass already added in add_tempered_glass_20251117.sql
-- Adding: glass_makeup, glass_color, privacy_glass, finish

ALTER TABLE measure_sheets
ADD COLUMN IF NOT EXISTS sgd_same_glass_makeup TINYINT(1) DEFAULT 0 AFTER default_sgd_same_glass_rating,
ADD COLUMN IF NOT EXISTS default_sgd_same_glass_makeup VARCHAR(255) AFTER sgd_same_glass_makeup,
ADD COLUMN IF NOT EXISTS sgd_same_glass_color TINYINT(1) DEFAULT 0 AFTER default_sgd_same_glass_makeup,
ADD COLUMN IF NOT EXISTS default_sgd_same_glass_color VARCHAR(255) AFTER sgd_same_glass_color,
ADD COLUMN IF NOT EXISTS sgd_same_privacy_glass TINYINT(1) DEFAULT 0 AFTER default_sgd_same_glass_color,
ADD COLUMN IF NOT EXISTS default_sgd_same_privacy_glass VARCHAR(255) AFTER sgd_same_privacy_glass,
ADD COLUMN IF NOT EXISTS sgd_same_finish TINYINT(1) DEFAULT 0 AFTER default_sgd_same_tempered_glass,
ADD COLUMN IF NOT EXISTS default_sgd_same_finish VARCHAR(255) AFTER sgd_same_finish;

-- ============================================================================
-- VERIFICATION QUERY
-- ============================================================================
-- Run this to verify all fields exist:
-- SELECT COLUMN_NAME 
-- FROM INFORMATION_SCHEMA.COLUMNS 
-- WHERE TABLE_NAME = 'measure_sheets' 
-- AND COLUMN_NAME LIKE '%window_same%' OR COLUMN_NAME LIKE '%sgd_same%' OR COLUMN_NAME LIKE '%swing_door_same%' OR COLUMN_NAME LIKE '%spec_door_same%'
-- ORDER BY COLUMN_NAME;



