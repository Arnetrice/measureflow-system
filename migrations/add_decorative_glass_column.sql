-- Migration: Add decorative_glass column to measure_lines table
-- Date: 2025-10-20
-- Description: Adds decorative_glass column for Swing Door specifications

ALTER TABLE measure_lines
ADD COLUMN decorative_glass VARCHAR(255) COMMENT 'Decorative glass details for swing doors';
