-- Migration: Create change orders tables
-- Date: 2026-03-20
-- Description: Add change_orders and change_order_fields tables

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

