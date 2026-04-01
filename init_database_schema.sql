-- STH ERP V2 Database Schema Initialization
-- This script creates all tables needed for the application
-- Created: 2025-11-01

-- Drop existing tables if they exist (be careful in production!)
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS measure_lines;
DROP TABLE IF EXISTS measure_sheet_status_history;
DROP TABLE IF EXISTS measure_sheets;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS properties;
DROP TABLE IF EXISTS materials;
DROP TABLE IF EXISTS product_lines;
SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- CUSTOMERS TABLE
-- ============================================================================
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    primary_phone VARCHAR(20),
    secondary_phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(2),
    zip VARCHAR(10),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_customer_name (last_name, first_name),
    INDEX idx_customer_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- PROPERTIES TABLE
-- ============================================================================
CREATE TABLE properties (
    property_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(2),
    zip VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL,
    INDEX idx_property_customer (customer_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- MEASURE SHEETS TABLE
-- ============================================================================
CREATE TABLE measure_sheets (
    measure_sheet_id INT AUTO_INCREMENT PRIMARY KEY,
    project_number VARCHAR(50) NOT NULL UNIQUE,
    version INT DEFAULT 1,
    branch VARCHAR(100) DEFAULT 'Tampa',
    customer_id INT NOT NULL,
    property_id INT,
    created_by VARCHAR(100) DEFAULT 'Unknown',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finalized_by VARCHAR(100),
    finalized_at TIMESTAMP NULL,
    measure_status VARCHAR(50) DEFAULT 'Draft',
    final_measure_status VARCHAR(50) DEFAULT 'Not Started',

    -- Financial options
    finance TINYINT(1) DEFAULT 0,

    -- General notes
    general_notes TEXT,
    final_notes TEXT,

    -- Manufacturers
    manufacturers JSON,
    manufacturer VARCHAR(20),  -- Legacy field

    -- Service options
    lift_scaffold TINYINT(1) DEFAULT 0,
    pool_screen TINYINT(1) DEFAULT 0,
    roof_access TINYINT(1) DEFAULT 0,

    -- Legacy color fields (deprecated)
    window_same_color TINYINT(1),
    door_same_color TINYINT(1),

    -- Product type includes
    includes_windows TINYINT(1) DEFAULT 1,
    includes_sgd TINYINT(1) DEFAULT 0,
    includes_swing_door TINYINT(1) DEFAULT 0,
    includes_spec_door TINYINT(1) DEFAULT 0,

    -- WINDOW DEFAULTS
    window_same_material TINYINT(1) DEFAULT 0,
    default_window_same_material VARCHAR(50),
    window_same_glass_rating TINYINT(1) DEFAULT 0,
    default_window_same_glass_rating VARCHAR(10),
    window_same_frame_color TINYINT(1) DEFAULT 0,
    default_window_same_frame_color VARCHAR(50),
    window_same_install_method TINYINT(1) DEFAULT 0,
    default_window_same_install_method VARCHAR(20),

    -- SLIDING GLASS DOOR (SGD) DEFAULTS
    sgd_same_material TINYINT(1) DEFAULT 0,
    default_sgd_same_material VARCHAR(50),
    sgd_same_glass_rating TINYINT(1) DEFAULT 0,
    default_sgd_same_glass_rating VARCHAR(10),
    sgd_same_hardware_finish TINYINT(1) DEFAULT 0,
    default_sgd_same_hardware_finish VARCHAR(50),
    sgd_same_frame_color TINYINT(1) DEFAULT 0,
    default_sgd_same_frame_color VARCHAR(50),

    -- SWING DOOR DEFAULTS
    swing_door_same_material TINYINT(1) DEFAULT 0,
    default_swing_door_same_material VARCHAR(255),
    swing_door_same_prefinish TINYINT(1) DEFAULT 0,
    default_swing_door_same_prefinish VARCHAR(50),
    swing_door_same_hardware_finish TINYINT(1) DEFAULT 0,
    default_swing_door_same_hardware_finish VARCHAR(50),
    swing_door_same_bore_prep TINYINT(1) DEFAULT 0,
    default_swing_door_same_bore_prep VARCHAR(20),
    swing_door_same_frame_color TINYINT(1) DEFAULT 0,
    default_swing_door_same_frame_color VARCHAR(255),
    swing_door_same_glass_rating TINYINT(1) DEFAULT 0,
    default_swing_door_same_glass_rating VARCHAR(255),
    swing_door_same_glass_makeup TINYINT(1) DEFAULT 0,
    default_swing_door_same_glass_makeup VARCHAR(255),
    swing_door_same_glass_color TINYINT(1) DEFAULT 0,
    default_swing_door_same_glass_color VARCHAR(255),
    swing_door_same_privacy_glass TINYINT(1) DEFAULT 0,
    default_swing_door_same_privacy_glass VARCHAR(255),

    -- SPECIALTY DOOR DEFAULTS
    spec_door_same_material TINYINT(1) DEFAULT 0,
    default_spec_door_same_material VARCHAR(255),
    spec_door_same_prefinish TINYINT(1) DEFAULT 0,
    default_spec_door_same_prefinish VARCHAR(50),
    spec_door_same_hardware_finish TINYINT(1) DEFAULT 0,
    default_spec_door_same_hardware_finish VARCHAR(50),
    spec_door_same_bore_prep TINYINT(1) DEFAULT 0,
    default_spec_door_same_bore_prep VARCHAR(20),
    spec_door_same_frame_color TINYINT(1) DEFAULT 0,
    default_spec_door_same_frame_color VARCHAR(255),
    spec_door_same_glass_rating TINYINT(1) DEFAULT 0,
    default_spec_door_same_glass_rating VARCHAR(255),
    spec_door_same_glass_makeup TINYINT(1) DEFAULT 0,
    default_spec_door_same_glass_makeup VARCHAR(255),
    spec_door_same_glass_color TINYINT(1) DEFAULT 0,
    default_spec_door_same_glass_color VARCHAR(255),
    spec_door_same_privacy_glass TINYINT(1) DEFAULT 0,
    default_spec_door_same_privacy_glass VARCHAR(255),
    spec_door_same_tempered_glass TINYINT(1) DEFAULT 0,
    default_spec_door_same_tempered_glass VARCHAR(255),

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (property_id) REFERENCES properties(property_id) ON DELETE SET NULL,
    INDEX idx_measure_sheets_customer (customer_id),
    INDEX idx_measure_sheets_project (project_number),
    INDEX idx_measure_sheets_status (measure_status),
    INDEX idx_measure_sheets_final_status (final_measure_status),
    INDEX idx_measure_sheets_branch (branch),
    INDEX idx_measure_sheets_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- MEASURE LINES TABLE
-- ============================================================================
CREATE TABLE measure_lines (
    line_id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL,
    line_item_number INT NOT NULL,

    -- Room and product type
    room VARCHAR(100),
    product_type VARCHAR(50),
    measure_type VARCHAR(20) DEFAULT 'Initial',

    -- Basic measurement fields
    floor VARCHAR(50),
    size_code VARCHAR(50),
    rough_width DECIMAL(10,2),
    rough_height DECIMAL(10,2),
    leg_height_initial DECIMAL(10,2),
    cutdown_height DECIMAL(10,2),
    cutdown_required TINYINT(1) DEFAULT 0,

    -- Initial measurements
    width_initial DECIMAL(10,2),
    height_initial DECIMAL(10,2),

    -- Final measurements
    width_final DECIMAL(10,2),
    height_final DECIMAL(10,2),
    leg_height_final DECIMAL(10,2),

    -- Quantity
    quantity INT DEFAULT 1,

    -- Notes
    notes TEXT,

    -- Unit and material type
    unit_type VARCHAR(50),
    material_type VARCHAR(100),

    -- Window specifications
    material VARCHAR(50),
    glass_rating VARCHAR(50),
    frame_color VARCHAR(50),
    install_method VARCHAR(50),

    -- Glass specifications
    glass_make_up VARCHAR(100),
    glass_color VARCHAR(50),
    privacy_glass VARCHAR(50),

    -- Grid specifications
    grid_type VARCHAR(50),
    grid_vertical_qty INT,
    grid_horizontal_qty INT,

    -- Hardware and finish
    hardware_finish VARCHAR(50),
    door_finish VARCHAR(100),
    bore_prep VARCHAR(50),

    -- Depth measurements
    frame_depth DECIMAL(10,2),
    track_depth DECIMAL(10,2),

    -- Door specifications
    swing_handing VARCHAR(20),

    -- Installation specifications
    wocd VARCHAR(50),
    mulled VARCHAR(50),
    fin_flange VARCHAR(50),
    int_trim VARCHAR(100),
    int_casing_pattern VARCHAR(100),
    ext_trim VARCHAR(100),
    ext_casing_pattern VARCHAR(100),
    drywall VARCHAR(50),
    stucco VARCHAR(50),

    -- Site conditions
    lift_scaffold TINYINT(1) DEFAULT 0,
    pool_screen TINYINT(1) DEFAULT 0,
    roof_access TINYINT(1) DEFAULT 0,

    -- Product manufacturer
    product_mfg VARCHAR(100),

    -- Specialty door specifications
    spec_door_decorative_glass VARCHAR(255),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    INDEX idx_measure_lines_sheet (measure_sheet_id),
    INDEX idx_measure_lines_product_type (product_type),
    INDEX idx_measure_lines_room (room)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- MEASURE SHEET STATUS HISTORY TABLE
-- ============================================================================
CREATE TABLE measure_sheet_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL,
    status_type VARCHAR(20) NOT NULL,  -- 'initial' or 'final'
    old_status VARCHAR(50),
    new_status VARCHAR(50) NOT NULL,
    changed_by VARCHAR(100) NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,

    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    INDEX idx_status_history_sheet (measure_sheet_id),
    INDEX idx_status_history_type (status_type),
    INDEX idx_status_history_date (changed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- CHANGE ORDERS TABLES
-- ============================================================================
CREATE TABLE IF NOT EXISTS change_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL,

    -- Lifecycle: Draft -> Submitted
    co_status VARCHAR(20) NOT NULL,

    -- When the CO was raised
    phase VARCHAR(50) NOT NULL,

    -- Core of the CO
    notes TEXT NOT NULL,

    created_by VARCHAR(100) NOT NULL,
    submitted_by VARCHAR(100),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP NULL,

    -- Email idempotency guard (set only after confirmed send)
    email_sent_at TIMESTAMP NULL,

    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    INDEX idx_change_orders_measure_sheet_id (measure_sheet_id),
    INDEX idx_change_orders_status (co_status),
    INDEX idx_change_orders_phase (phase),
    INDEX idx_change_orders_email_sent_at (email_sent_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS change_order_fields (
    id INT AUTO_INCREMENT PRIMARY KEY,
    change_order_id INT NOT NULL,

    -- Canonical DB column name (never positional index)
    field_name VARCHAR(255) NOT NULL,

    -- Observed old value and proposed new value
    old_value TEXT,
    new_value TEXT,

    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (change_order_id) REFERENCES change_orders(id) ON DELETE CASCADE,
    INDEX idx_change_order_fields_change_order_id (change_order_id),
    INDEX idx_change_order_fields_field_name (field_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- NOTES ON REMOVED TABLES:
-- ============================================================================
-- 1. window_defaults/door_defaults - All defaults stored in measure_sheets columns
-- 2. materials/product_lines - Not effectively used, structure mismatch with code
--    Material selections use frontend hardcoded values instead

-- ============================================================================
-- INITIAL DATA (Optional)
-- ============================================================================
-- You can add some initial test data here if needed

SELECT 'Database schema created successfully!' AS status;
