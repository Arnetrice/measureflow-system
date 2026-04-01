# Default Fields Specification - Single Source of Truth

This document defines ALL default fields for measure sheets. This is the authoritative reference.

## Field Naming Convention
- Toggle fields: `{product_type}_same_{field_name}` (TINYINT, 0/1)
- Default fields: `default_{product_type}_same_{field_name}` (VARCHAR)

## WINDOWS (6 toggle/default pairs = 12 fields)

| Toggle Field | Default Field | Description |
|-------------|---------------|-------------|
| `window_same_material` | `default_window_same_material` | Window type/material |
| `window_same_glass_rating` | `default_window_same_glass_rating` | Glass rating (e.g., "Double Pane") |
| `window_same_glass_makeup` | `default_window_same_glass_makeup` | Glass makeup (e.g., "Insulated Pane") |
| `window_same_glass_color` | `default_window_same_glass_color` | Glass color (e.g., "Clear", "Bronze") |
| `window_same_privacy_glass` | `default_window_same_privacy_glass` | Privacy glass (Yes/No) |
| `window_same_tempered_glass` | `default_window_same_tempered_glass` | Tempered glass (Yes/No) |
| `window_same_frame_color` | `default_window_same_frame_color` | Frame color |
| `window_same_install_method` | `default_window_same_install_method` | Installation method |

**Total: 8 toggle/default pairs = 16 fields**

## SLIDING GLASS DOOR / SGD (9 toggle/default pairs = 18 fields)

| Toggle Field | Default Field | Description |
|-------------|---------------|-------------|
| `sgd_same_material` | `default_sgd_same_material` | Door type/material |
| `sgd_same_glass_rating` | `default_sgd_same_glass_rating` | Glass rating |
| `sgd_same_glass_makeup` | `default_sgd_same_glass_makeup` | Glass makeup |
| `sgd_same_glass_color` | `default_sgd_same_glass_color` | Glass color |
| `sgd_same_privacy_glass` | `default_sgd_same_privacy_glass` | Privacy glass |
| `sgd_same_tempered_glass` | `default_sgd_same_tempered_glass` | Tempered glass |
| `sgd_same_hardware_finish` | `default_sgd_same_hardware_finish` | Hardware finish |
| `sgd_same_frame_color` | `default_sgd_same_frame_color` | Frame color |
| `sgd_same_finish` | `default_sgd_same_finish` | Door finish (Smooth/Woodgrain) |

**Total: 9 toggle/default pairs = 18 fields**

## SWING DOOR (10 toggle/default pairs = 20 fields)

| Toggle Field | Default Field | Description |
|-------------|---------------|-------------|
| `swing_door_same_material` | `default_swing_door_same_material` | Door material |
| `swing_door_same_frame_color` | `default_swing_door_same_frame_color` | Frame color |
| `swing_door_same_glass_rating` | `default_swing_door_same_glass_rating` | Glass rating |
| `swing_door_same_glass_makeup` | `default_swing_door_same_glass_makeup` | Glass makeup |
| `swing_door_same_glass_color` | `default_swing_door_same_glass_color` | Glass color |
| `swing_door_same_privacy_glass` | `default_swing_door_same_privacy_glass` | Privacy glass |
| `swing_door_same_tempered_glass` | `default_swing_door_same_tempered_glass` | Tempered glass |
| `swing_door_same_hardware_finish` | `default_swing_door_same_hardware_finish` | Hardware finish |
| `swing_door_same_bore_prep` | `default_swing_door_same_bore_prep` | Bore prep |
| `swing_door_same_prefinish` | `default_swing_door_same_prefinish` | Prefinish |

**Total: 10 toggle/default pairs = 20 fields**

## SPECIALTY DOOR (10 toggle/default pairs = 20 fields)

| Toggle Field | Default Field | Description |
|-------------|---------------|-------------|
| `spec_door_same_material` | `default_spec_door_same_material` | Door material |
| `spec_door_same_frame_color` | `default_spec_door_same_frame_color` | Frame color |
| `spec_door_same_glass_rating` | `default_spec_door_same_glass_rating` | Glass rating |
| `spec_door_same_glass_makeup` | `default_spec_door_same_glass_makeup` | Glass makeup |
| `spec_door_same_glass_color` | `default_spec_door_same_glass_color` | Glass color |
| `spec_door_same_privacy_glass` | `default_spec_door_same_privacy_glass` | Privacy glass |
| `spec_door_same_tempered_glass` | `default_spec_door_same_tempered_glass` | Tempered glass |
| `spec_door_same_hardware_finish` | `default_spec_door_same_hardware_finish` | Hardware finish |
| `spec_door_same_bore_prep` | `default_spec_door_same_bore_prep` | Bore prep |
| `spec_door_same_prefinish` | `default_spec_door_same_prefinish` | Prefinish |

**Total: 10 toggle/default pairs = 20 fields**

## GRAND TOTAL
- **Windows**: 16 fields (8 pairs)
- **SGD**: 18 fields (9 pairs)
- **Swing Door**: 20 fields (10 pairs)
- **Specialty Door**: 20 fields (10 pairs)
- **TOTAL: 74 fields (37 toggle/default pairs)**

## Field Order in Database
Fields should be ordered by product type, then alphabetically within each product type.

## Critical Notes
1. **NEVER use `door_same_tempered_glass`** - Always use `sgd_same_tempered_glass` for Sliding Glass Doors
2. All toggle fields are TINYINT(1) DEFAULT 0
3. All default fields are VARCHAR(255) or VARCHAR(50) depending on expected length
4. All fields must be present in:
   - Database schema
   - Form collection (JavaScript)
   - Database UPDATE query
   - Database SELECT query
   - Search service mapping
   - Controller return object



