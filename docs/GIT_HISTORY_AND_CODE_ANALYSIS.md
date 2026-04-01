# Git History and Code Analysis: Schema Evolution
**Date:** 2026-01-19
**Analysis By:** Claude Code

## Executive Summary

**CRITICAL FINDING:** The database schema contains 30+ product-specific columns (`swing_door_*`, `spec_door_*`, `sgd_*`) in the `measure_lines` table that **ARE COMPLETELY UNUSED** by the Python code. The code only uses generic fields.

---

## Git History Timeline

### Nov 1, 2025 - Original Database Recreation (Commit: 81d5efb)
**Author:** Arnetrice Smith
**Commit Message:** "Database recreation and cleanup + fix FastAPI deprecation warning"

**Major Changes:**
- Recreated MySQL database with clean schema
- **REMOVED 4 tables:** `window_defaults`, `door_defaults`, `materials`, `product_lines`
- **Consolidated defaults** into `measure_sheets` table columns
- **Created measure_lines** with both:
  - Generic fields (material_type, hardware_finish, bore_prep, etc.)
  - Product-specific fields (swing_door_*, spec_door_*, sgd_*)

**Architectural Decision:**
All defaults moved from separate tables into `measure_sheets` columns. This was the RIGHT decision and is working correctly.

---

### Nov 3, 2025 - Added 33 Missing Columns (Commit: b4a5981)
**Commit Message:** "Fix: Add 33 missing columns to measure_lines table - Schema was missing critical columns - Now measure_lines has 74 columns total"

**Added via `update_measure_lines_schema.sql`:**
```sql
-- Generic fields added:
floor, size_code, rough_width, rough_height, leg_height_initial, cutdown_height, cutdown_required
unit_type, material_type
glass_make_up, glass_color, privacy_glass
grid_type, grid_vertical_qty, grid_horizontal_qty
hardware_finish, door_finish, bore_prep
frame_depth, track_depth
swing_handing
wocd, mulled, fin_flange, int_trim, ext_trim, ext_casing_pattern, drywall, stucco
lift_scaffold, pool_screen, roof_access
product_mfg
```

**Key Observation:**
- Only GENERIC fields were added
- No swing_door_* or spec_door_* fields added
- This indicates the developer intended to use generic fields for ALL product types

---

### Jan 10, 2026 - Major Updates (Commit: 0421014)
**Commit Message:** "Major updates: Combined Trim columns, Glass columns, Oriel Sash fixes..."

**Changes:**
- Combined Interior/Exterior Trim into single column
- Combined Privacy Glass/Tempered Glass into single column
- Fixed Oriel Sash functionality
- **Added `tempered_glass` as generic field** to measure_lines

**Note:** Still no usage of product-specific prefixed fields

---

## Code Analysis: What Fields Are Actually Used?

### measure_sheet_db.py - Line Creation Logic (Lines 1604-1768)

#### Windows (Lines 1616-1622)
```python
if product_type == 'Window':
    # Uses GENERIC fields:
    line_item['material_type'] = default_window_same_material
    line_item['glass_rating'] = default_window_same_glass_rating
    line_item['frame_color'] = default_window_same_frame_color
    line_item['fin_flange'] = default_window_same_install_method
```
**Fields Written:** Generic fields only

---

#### SGD (Lines 1624-1640)
```python
elif product_type == 'Sliding Glass Door':
    # Uses GENERIC fields:
    line_item['material_type'] = default_sgd_same_material
    line_item['glass_rating'] = default_sgd_same_glass_rating
    line_item['hardware_finish'] = default_sgd_same_hardware_finish
    line_item['frame_color'] = default_sgd_same_frame_color
```
**Fields Written:** Generic fields only
**DOES NOT USE:** `sgd_material`, `sgd_glass_rating`, `sgd_hardware_finish`, `sgd_frame_color`

**Missing Default Applications:**
- glass_make_up (default exists in measure_sheets but not applied!)
- glass_color (default exists in measure_sheets but not applied!)
- privacy_glass (default exists in measure_sheets but not applied!)
- tempered_glass (default MISSING from measure_sheets entirely!)
- finish/door_finish (default exists but not applied!)

---

#### Swing Doors (Lines 1642-1654)
```python
elif product_type == 'Swing Door':
    # Uses GENERIC fields:
    line_item['door_finish'] = default_swing_door_same_prefinish
    line_item['hardware_finish'] = default_swing_door_same_hardware_finish
    line_item['bore_prep'] = default_swing_door_same_bore_prep
```
**Fields Written:** Generic fields only
**DOES NOT USE:** `swing_door_material`, `swing_door_prefinish`, `swing_door_hardware_finish`, `swing_door_bore_prep`, `swing_door_frame_color`, `swing_door_glass_rating`, `swing_door_glass_makeup`, `swing_door_glass_color`, `swing_door_privacy_glass`

**Missing Default Applications:**
- material (default exists: default_swing_door_same_material)
- frame_color (default exists: default_swing_door_same_frame_color)
- glass_rating (default exists: default_swing_door_same_glass_rating)
- glass_makeup (default exists: default_swing_door_same_glass_makeup)
- glass_color (default exists: default_swing_door_same_glass_color)
- privacy_glass (default exists: default_swing_door_same_privacy_glass)
- tempered_glass (default MISSING from measure_sheets!)

---

#### Specialty Doors (Lines 1656-1668)
```python
elif product_type == 'Specialty Door':
    # Uses GENERIC fields:
    line_item['door_finish'] = default_spec_door_same_prefinish
    line_item['hardware_finish'] = default_spec_door_same_hardware_finish
    line_item['bore_prep'] = default_spec_door_same_bore_prep
```
**Fields Written:** Generic fields only
**DOES NOT USE:** `spec_door_material`, `spec_door_prefinish`, `spec_door_hardware_finish`, `spec_door_bore_prep`, `spec_door_frame_color`, `spec_door_glass_rating`, `spec_door_glass_makeup`, `spec_door_glass_color`, `spec_door_privacy_glass`, `spec_door_decorative_glass`

**Missing Default Applications:**
- material (default exists: default_spec_door_same_material)
- frame_color (default exists: default_spec_door_same_frame_color)
- glass_rating (default exists: default_spec_door_same_glass_rating)
- glass_makeup (default exists: default_spec_door_same_glass_makeup)
- glass_color (default exists: default_spec_door_same_glass_color)
- privacy_glass (default exists: default_spec_door_same_privacy_glass)
- tempered_glass (default MISSING from measure_sheets!)

---

### INSERT Statement Analysis (Lines 1729-1745)

The INSERT statement for creating measure lines uses ONLY these fields:
```sql
INSERT INTO measure_lines (
    measure_sheet_id, line_item_number, room, product_type,
    width_initial, height_initial, quantity, notes, measure_type,
    floor, size_code, rough_width, rough_height, leg_height_initial, cutdown_height, cutdown_required,
    unit_type, material_type, frame_color,
    glass_make_up, glass_rating, glass_color, privacy_glass, tempered_glass,
    grid_type, grid_vertical_qty, grid_horizontal_qty,
    hardware_finish, door_finish, bore_prep,
    frame_depth, track_depth, swing_handing, spec_door_decorative_glass,
    wocd, mulled, fin_flange, int_trim, int_casing_pattern, ext_trim, ext_casing_pattern,
    drywall, stucco, lift_scaffold, pool_screen, roof_access, product_mfg
)
```

**Notice:**
- ✅ Uses `material_type` (generic)
- ✅ Uses `hardware_finish` (generic)
- ✅ Uses `door_finish` (generic)
- ✅ Uses `bore_prep` (generic)
- ✅ Uses `tempered_glass` (generic)
- ❌ **NEVER uses `swing_door_*` fields**
- ❌ **NEVER uses `spec_door_*` fields**
- ❌ **NEVER uses `sgd_*` fields**

---

## Python Code Search Results

**Search:** All Python files for usage of product-specific fields
```bash
grep -r "swing_door_material\|swing_door_prefinish\|spec_door_material\|spec_door_prefinish\|sgd_material" **/*.py
```

**Result:** **NO MATCHES FOUND**

**Conclusion:** The product-specific prefixed columns in measure_lines are **DEAD CODE** in the schema. They exist but are never read from or written to by any Python code.

---

## Discovered Inconsistencies

### 1. Schema vs Code Mismatch

**In Schema (init_database_schema.sql):**
```sql
-- SGD fields exist
sgd_material VARCHAR(50),
sgd_glass_rating VARCHAR(50),
sgd_hardware_finish VARCHAR(50),
sgd_frame_color VARCHAR(50),

-- Swing door fields exist (9 fields)
swing_door_material VARCHAR(255),
swing_door_prefinish VARCHAR(50),
... (7 more)

-- Specialty door fields exist (10 fields)
spec_door_material VARCHAR(255),
spec_door_prefinish VARCHAR(50),
... (8 more)
```

**In Code (measure_sheet_db.py):**
```python
# ONLY uses generic fields for ALL product types
"material_type": line_item.get('material_type', ''),
"hardware_finish": line_item.get('hardware_finish', ''),
"door_finish": line_item.get('door_finish', ''),
"bore_prep": line_item.get('bore_prep', ''),
```

**Status:** ❌ Schema has 30+ unused columns

---

### 2. Missing Default Applications

**In measure_sheets (defaults exist):**
- ✅ `default_swing_door_same_material` (exists)
- ✅ `default_swing_door_same_frame_color` (exists)
- ✅ `default_swing_door_same_glass_rating` (exists)
- ✅ `default_swing_door_same_glass_makeup` (exists)
- ✅ `default_swing_door_same_glass_color` (exists)
- ✅ `default_swing_door_same_privacy_glass` (exists)

**In Code (NOT being applied to line items):**
```python
# Code ONLY applies these 3 defaults for Swing Doors:
line_item['door_finish'] = default_swing_door_same_prefinish
line_item['hardware_finish'] = default_swing_door_same_hardware_finish
line_item['bore_prep'] = default_swing_door_same_bore_prep

# Missing applications:
# line_item['material_type'] = default_swing_door_same_material  ❌
# line_item['frame_color'] = default_swing_door_same_frame_color  ❌
# line_item['glass_rating'] = default_swing_door_same_glass_rating  ❌
# line_item['glass_make_up'] = default_swing_door_same_glass_makeup  ❌
# line_item['glass_color'] = default_swing_door_same_glass_color  ❌
# line_item['privacy_glass'] = default_swing_door_same_privacy_glass  ❌
```

**Same issue for Specialty Doors and SGD!**

---

### 3. Missing Tempered Glass Fields

**In measure_sheets:**
- ✅ `default_window_same_tempered_glass` (exists)
- ✅ `default_sgd_same_tempered_glass` (exists)
- ✅ `default_swing_door_same_tempered_glass` (exists)
- ❌ `default_spec_door_same_tempered_glass` (**MISSING!**)

**In measure_lines:**
- ✅ `tempered_glass` (generic field exists as of Jan 10, 2026)

**In Code:**
- ❌ Tempered glass defaults are **NEVER applied** to line items for ANY product type

---

## Root Cause Analysis

### Why This Happened:

1. **Nov 1, 2025:** Developer created schema with BOTH generic fields AND product-specific prefixed fields
   - Likely copied from example or wanted flexibility
   - Didn't realize they would only use generic fields

2. **Nov 3, 2025:** Developer added missing GENERIC fields
   - Reinforced decision to use generic fields
   - Product-specific fields left in schema but unused

3. **Ongoing:** Developer has been applying defaults INCOMPLETELY
   - Only 3-4 defaults applied per product type
   - Should be applying 6-10 defaults per product type
   - Tempered glass never applied

4. **Today (Jan 19, 2026):** User discovered data corruption
   - Frontend sends `default_spec_door_same_tempered_glass`
   - Backend database doesn't have the column
   - Data gets shifted/corrupted

---

## Recommendations

### Option A: Clean Up Unused Columns (RECOMMENDED)
**Remove dead code from schema:**

```sql
-- Drop unused product-specific columns
ALTER TABLE measure_lines
DROP COLUMN sgd_material,
DROP COLUMN sgd_glass_rating,
DROP COLUMN sgd_hardware_finish,
DROP COLUMN sgd_frame_color,
DROP COLUMN swing_door_material,
DROP COLUMN swing_door_prefinish,
DROP COLUMN swing_door_hardware_finish,
DROP COLUMN swing_door_bore_prep,
DROP COLUMN swing_door_frame_color,
DROP COLUMN swing_door_glass_rating,
DROP COLUMN swing_door_glass_makeup,
DROP COLUMN swing_door_glass_color,
DROP COLUMN swing_door_privacy_glass,
DROP COLUMN spec_door_material,
DROP COLUMN spec_door_prefinish,
DROP COLUMN spec_door_hardware_finish,
DROP COLUMN spec_door_bore_prep,
DROP COLUMN spec_door_frame_color,
DROP COLUMN spec_door_glass_rating,
DROP COLUMN spec_door_glass_makeup,
DROP COLUMN spec_door_glass_color,
DROP COLUMN spec_door_privacy_glass,
DROP COLUMN spec_door_decorative_glass;
```

**Pros:**
- ✅ Removes confusion
- ✅ Reduces schema complexity
- ✅ Matches actual code behavior
- ✅ No code changes needed

**Cons:**
- ❌ Loses potential future flexibility
- ❌ Breaking change if anyone manually queries these columns

---

### Option B: Complete the Implementation
**Use the product-specific fields as intended:**

Requires:
1. Rewrite all INSERT/UPDATE statements to use product-specific fields
2. Rewrite PDF generation to read product-specific fields
3. Update frontend to send product-specific field names
4. Much larger refactor

**Verdict:** Not recommended - generic fields work fine

---

### Option C: Hybrid - Document and Keep for Now
**Keep unused columns, document they're unused:**

```sql
-- Add comments to schema
ALTER TABLE measure_lines MODIFY sgd_material VARCHAR(50)
COMMENT 'UNUSED - Code uses generic material_type instead';
```

**Pros:**
- ✅ Minimal changes
- ✅ Preserves flexibility

**Cons:**
- ❌ Still confusing for developers
- ❌ Wastes database space

---

## Immediate Actions Required

### Critical (Blocks current functionality):
1. ✅ Add `spec_door_same_tempered_glass` to measure_sheets table
2. ✅ Add `default_spec_door_same_tempered_glass` to measure_sheets table
3. ⬜ Update backend to save these fields
4. ⬜ Update backend to load these fields

### High Priority (Incomplete functionality):
1. ⬜ Apply ALL defaults to line items, not just 3-4
2. ⬜ Add tempered_glass default application for ALL product types
3. ⬜ Add missing SGD default applications (glass_makeup, glass_color, privacy_glass, finish)

### Medium Priority (Clean up):
1. ⬜ Decide on Option A, B, or C above
2. ⬜ Create migration plan
3. ⬜ Update documentation

---

## Conclusion

The database schema contains significant bloat with 30+ unused columns. The code correctly uses generic fields for all product types, but:

1. **Defaults are stored correctly** in measure_sheets ✅
2. **Defaults are applied incompletely** to line items ❌
3. **Schema has dead code** with unused product-specific columns ❌
4. **Missing tempered_glass** for specialty doors in defaults ❌

**Recommendation:** Fix the immediate blocker (add spec_door tempered_glass), then clean up unused columns and complete default applications.
