-- Migration: Add tempered glass fields
-- Created: 2025-11-17
-- Description: Adds tempered glass toggle/default fields to measure_sheets and tempered_glass field to measure_lines

-- Add tempered_glass field to measure_lines (similar to privacy_glass)
ALTER TABLE measure_lines
ADD COLUMN tempered_glass VARCHAR(50) AFTER privacy_glass;

-- Add window tempered glass toggle and default fields to measure_sheets
ALTER TABLE measure_sheets
ADD COLUMN window_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER default_window_same_install_method,
ADD COLUMN default_window_same_tempered_glass VARCHAR(50) AFTER window_same_tempered_glass;

-- Add SGD tempered glass toggle and default fields to measure_sheets
ALTER TABLE measure_sheets
ADD COLUMN sgd_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER default_sgd_same_frame_color,
ADD COLUMN default_sgd_same_tempered_glass VARCHAR(50) AFTER sgd_same_tempered_glass;

-- Add swing door tempered glass toggle and default fields to measure_sheets
ALTER TABLE measure_sheets
ADD COLUMN swing_door_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER default_swing_door_same_privacy_glass,
ADD COLUMN default_swing_door_same_tempered_glass VARCHAR(50) AFTER swing_door_same_tempered_glass;

-- Add specialty door tempered glass toggle and default fields to measure_sheets
ALTER TABLE measure_sheets
ADD COLUMN spec_door_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER default_spec_door_same_privacy_glass,
ADD COLUMN default_spec_door_same_tempered_glass VARCHAR(50) AFTER spec_door_same_tempered_glass;
