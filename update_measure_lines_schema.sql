-- Add missing columns to measure_lines table to match code expectations

ALTER TABLE measure_lines
    -- Basic measurement fields
    ADD COLUMN floor VARCHAR(50) AFTER measure_type,
    ADD COLUMN size_code VARCHAR(50) AFTER floor,
    ADD COLUMN rough_width DECIMAL(10,2) AFTER size_code,
    ADD COLUMN rough_height DECIMAL(10,2) AFTER rough_width,
    ADD COLUMN leg_height_initial DECIMAL(10,2) AFTER rough_height,
    ADD COLUMN cutdown_height DECIMAL(10,2) AFTER leg_height_initial,
    ADD COLUMN cutdown_required TINYINT(1) DEFAULT 0 AFTER cutdown_height,

    -- Unit and material type
    ADD COLUMN unit_type VARCHAR(50) AFTER cutdown_required,
    ADD COLUMN material_type VARCHAR(100) AFTER unit_type,

    -- Glass specifications
    ADD COLUMN glass_make_up VARCHAR(100) AFTER frame_color,
    ADD COLUMN glass_color VARCHAR(50) AFTER glass_rating,
    ADD COLUMN privacy_glass VARCHAR(50) AFTER glass_color,

    -- Grid specifications
    ADD COLUMN grid_type VARCHAR(50) AFTER privacy_glass,
    ADD COLUMN grid_vertical_qty INT AFTER grid_type,
    ADD COLUMN grid_horizontal_qty INT AFTER grid_vertical_qty,

    -- Hardware and finish
    ADD COLUMN hardware_finish VARCHAR(50) AFTER grid_horizontal_qty,
    ADD COLUMN door_finish VARCHAR(100) AFTER hardware_finish,
    ADD COLUMN bore_prep VARCHAR(50) AFTER door_finish,

    -- Depth measurements
    ADD COLUMN frame_depth DECIMAL(10,2) AFTER bore_prep,
    ADD COLUMN track_depth DECIMAL(10,2) AFTER frame_depth,

    -- Door specifications
    ADD COLUMN swing_handing VARCHAR(20) AFTER track_depth,

    -- Installation specifications
    ADD COLUMN wocd VARCHAR(50) AFTER swing_handing,
    ADD COLUMN mulled VARCHAR(50) AFTER wocd,
    ADD COLUMN fin_flange VARCHAR(50) AFTER mulled,
    ADD COLUMN int_trim VARCHAR(100) AFTER fin_flange,
    ADD COLUMN ext_trim VARCHAR(100) AFTER int_trim,
    ADD COLUMN ext_casing_pattern VARCHAR(100) AFTER ext_trim,
    ADD COLUMN drywall VARCHAR(50) AFTER ext_casing_pattern,
    ADD COLUMN stucco VARCHAR(50) AFTER drywall,

    -- Site conditions
    ADD COLUMN lift_scaffold TINYINT(1) DEFAULT 0 AFTER stucco,
    ADD COLUMN pool_screen TINYINT(1) DEFAULT 0 AFTER lift_scaffold,
    ADD COLUMN roof_access TINYINT(1) DEFAULT 0 AFTER pool_screen,

    -- Product manufacturer
    ADD COLUMN product_mfg VARCHAR(100) AFTER roof_access;
