# Database Standardization Plan
**Date:** 2026-01-19
**Status:** Draft - Awaiting User Decision

---

## Summary of Findings

After comprehensive analysis of the git history and code:

1. ✅ **Defaults are correctly stored** in `measure_sheets` table
2. ❌ **30+ columns in `measure_lines` are UNUSED** (swing_door_*, spec_door_*, sgd_*)
3. ❌ **Defaults are incompletely applied** (only 3-4 out of 10 fields per product type)
4. ❌ **Missing tempered_glass** fields for specialty doors in measure_sheets
5. ❌ **tempered_glass defaults never applied** to any line items

---

## Recommended Plan: Phased Approach

### Phase 1: Fix Immediate Blockers (TODAY)
**Goal:** Restore broken functionality

#### 1.1 Add Missing Tempered Glass Fields to measure_sheets
```sql
ALTER TABLE measure_sheets
ADD COLUMN spec_door_same_tempered_glass TINYINT(1) DEFAULT 0 AFTER spec_door_same_privacy_glass,
ADD COLUMN default_spec_door_same_tempered_glass VARCHAR(255) AFTER spec_door_same_tempered_glass;
```

**Files to Update:**
- ✅ `migrations/add_spec_door_tempered_glass_fields.sql` (created)
- ⬜ `src/core/database/measure_sheet_db.py` - `_create_measure_sheet()` function
- ⬜ `src/core/database/measure_sheet_db.py` - `get_measure_sheet_by_id()` function
- ⬜ `src/core/database/measure_sheet_db.py` - `update_measure_sheet()` function

**Testing:**
- ⬜ Create new specialty door measure sheet
- ⬜ Set tempered glass = "Black"
- ⬜ Verify it saves correctly
- ⬜ Reload form and verify correct value displays

---

###Phase 2: Complete Default Applications (NEXT)
**Goal:** Apply ALL defaults to line items, not just 3-4 fields

#### 2.1 Windows - Add Missing Default Applications
**Currently Applied (4):**
- material_type
- glass_rating
- frame_color
- fin_flange

**Missing Applications (4):**
- glass_make_up ← default exists: default_window_same_glass_makeup
- glass_color ← default exists: default_window_same_glass_color
- privacy_glass ← default exists: default_window_same_privacy_glass
- tempered_glass ← default exists: default_window_same_tempered_glass

---

#### 2.2 SGD - Add Missing Default Applications
**Currently Applied (4):**
- material_type
- glass_rating
- hardware_finish
- frame_color

**Missing Applications (5):**
- glass_make_up ← default exists: default_sgd_same_glass_makeup
- glass_color ← default exists: default_sgd_same_glass_color
- privacy_glass ← default exists: default_sgd_same_privacy_glass
- tempered_glass ← default exists: default_sgd_same_tempered_glass
- door_finish ← default exists: default_sgd_same_finish

---

#### 2.3 Swing Doors - Add Missing Default Applications
**Currently Applied (3):**
- door_finish
- hardware_finish
- bore_prep

**Missing Applications (7):**
- material_type ← default exists: default_swing_door_same_material
- frame_color ← default exists: default_swing_door_same_frame_color
- glass_rating ← default exists: default_swing_door_same_glass_rating
- glass_make_up ← default exists: default_swing_door_same_glass_makeup
- glass_color ← default exists: default_swing_door_same_glass_color
- privacy_glass ← default exists: default_swing_door_same_privacy_glass
- tempered_glass ← default exists: default_swing_door_same_tempered_glass (AFTER Phase 1)

---

#### 2.4 Specialty Doors - Add Missing Default Applications
**Currently Applied (3):**
- door_finish
- hardware_finish
- bore_prep

**Missing Applications (7):**
- material_type ← default exists: default_spec_door_same_material
- frame_color ← default exists: default_spec_door_same_frame_color
- glass_rating ← default exists: default_spec_door_same_glass_rating
- glass_make_up ← default exists: default_spec_door_same_glass_makeup
- glass_color ← default exists: default_spec_door_same_glass_color
- privacy_glass ← default exists: default_spec_door_same_privacy_glass
- tempered_glass ← default exists: default_spec_door_same_tempered_glass (AFTER Phase 1)

---

#### 2.5 Code Changes Required

**File:** `src/core/database/measure_sheet_db.py`
**Function:** `_create_measure_line()` (around line 1604)

**Change 1 - Add to defaults query:**
```python
defaults_query = text("""
    SELECT
        window_same_material, default_window_same_material,
        window_same_glass_rating, default_window_same_glass_rating,
        window_same_glass_makeup, default_window_same_glass_makeup,     -- ADD
        window_same_glass_color, default_window_same_glass_color,       -- ADD
        window_same_privacy_glass, default_window_same_privacy_glass,   -- ADD
        window_same_tempered_glass, default_window_same_tempered_glass, -- ADD
        window_same_frame_color, default_window_same_frame_color,
        window_same_install_method, default_window_same_install_method,
        sgd_same_material, default_sgd_same_material,
        sgd_same_glass_rating, default_sgd_same_glass_rating,
        sgd_same_glass_makeup, default_sgd_same_glass_makeup,           -- ADD
        sgd_same_glass_color, default_sgd_same_glass_color,             -- ADD
        sgd_same_privacy_glass, default_sgd_same_privacy_glass,         -- ADD
        sgd_same_tempered_glass, default_sgd_same_tempered_glass,       -- ADD
        sgd_same_hardware_finish, default_sgd_same_hardware_finish,
        sgd_same_frame_color, default_sgd_same_frame_color,
        sgd_same_finish, default_sgd_same_finish,                       -- ADD
        swing_door_same_material, default_swing_door_same_material,     -- ADD
        swing_door_same_frame_color, default_swing_door_same_frame_color, -- ADD
        swing_door_same_glass_rating, default_swing_door_same_glass_rating, -- ADD
        swing_door_same_glass_makeup, default_swing_door_same_glass_makeup, -- ADD
        swing_door_same_glass_color, default_swing_door_same_glass_color,   -- ADD
        swing_door_same_privacy_glass, default_swing_door_same_privacy_glass, -- ADD
        swing_door_same_tempered_glass, default_swing_door_same_tempered_glass, -- ADD
        swing_door_same_prefinish, default_swing_door_same_prefinish,
        swing_door_same_hardware_finish, default_swing_door_same_hardware_finish,
        swing_door_same_bore_prep, default_swing_door_same_bore_prep,
        spec_door_same_material, default_spec_door_same_material,       -- ADD
        spec_door_same_frame_color, default_spec_door_same_frame_color, -- ADD
        spec_door_same_glass_rating, default_spec_door_same_glass_rating, -- ADD
        spec_door_same_glass_makeup, default_spec_door_same_glass_makeup, -- ADD
        spec_door_same_glass_color, default_spec_door_same_glass_color,   -- ADD
        spec_door_same_privacy_glass, default_spec_door_same_privacy_glass, -- ADD
        spec_door_same_tempered_glass, default_spec_door_same_tempered_glass, -- ADD (Phase 1)
        spec_door_same_prefinish, default_spec_door_same_prefinish,
        spec_door_same_hardware_finish, default_spec_door_same_hardware_finish,
        spec_door_same_bore_prep, default_spec_door_same_bore_prep
    FROM measure_sheets
    WHERE measure_sheet_id = :measure_sheet_id
""")
```

**Change 2 - Add default applications:**
```python
if product_type == 'Window':
    # Existing
    if defaults_result[0] and not line_item.get('material_type'):
        line_item['material_type'] = defaults_result[1] or ''
    if defaults_result[2] and not line_item.get('glass_rating'):
        line_item['glass_rating'] = defaults_result[3] or ''

    # NEW - Add missing
    if defaults_result[4] and not line_item.get('glass_make_up'):
        line_item['glass_make_up'] = defaults_result[5] or ''
    if defaults_result[6] and not line_item.get('glass_color'):
        line_item['glass_color'] = defaults_result[7] or ''
    if defaults_result[8] and not line_item.get('privacy_glass'):
        line_item['privacy_glass'] = defaults_result[9] or ''
    if defaults_result[10] and not line_item.get('tempered_glass'):
        line_item['tempered_glass'] = defaults_result[11] or ''

    # ... existing frame_color, install_method

# Repeat similar pattern for SGD, Swing Door, Specialty Door
```

**Testing:**
- ⬜ Create measure sheet with all defaults set
- ⬜ Verify all defaults apply to line items
- ⬜ Check PDF shows all default values

---

### Phase 3: Clean Up Dead Code (AFTER Phase 2)
**Goal:** Remove unused columns from schema

#### 3.1 Decision Point
**Choose ONE option:**

**Option A: Remove All Unused Columns (RECOMMENDED)**
```sql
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
- Cleaner schema
- Matches code reality
- No performance impact (unused anyway)

**Cons:**
- Breaking change
- Loses potential flexibility

---

**Option B: Keep But Document**
```sql
-- Update init_database_schema.sql with comments
-- UNUSED columns (kept for future flexibility)
sgd_material VARCHAR(50) COMMENT 'UNUSED - code uses generic material_type',
...
```

**Pros:**
- Preserves flexibility
- No breaking changes

**Cons:**
- Still confusing
- Wastes space

---

**Option C: Fully Implement Product-Specific Fields**
**NOT RECOMMENDED** - Requires massive refactor with no benefit

---

### Phase 4: Update Documentation (ONGOING)
**Goal:** Keep documentation in sync

#### 4.1 Files to Update
- ⬜ `init_database_schema.sql` - Add comments for all columns
- ⬜ `README.md` - Document defaults architecture
- ⬜ `FIELD_MAPPINGS.md` - Create reference for frontend/backend field names
- ⬜ Code comments in `measure_sheet_db.py`

---

## Migration Checklist

### Before Starting
- [ ] Back up production database
- [ ] Test in development environment
- [ ] Verify no data loss

### Phase 1 Execution
- [ ] Run migration: `add_spec_door_tempered_glass_fields.sql`
- [ ] Update `_create_measure_sheet()` - add to UPDATE statement
- [ ] Update `_create_measure_sheet()` - add to parameters
- [ ] Update `get_measure_sheet_by_id()` - add to result mapping
- [ ] Update `update_measure_sheet()` - add to UPDATE statement
- [ ] Test create specialty door measure sheet
- [ ] Test edit specialty door measure sheet
- [ ] Test tempered glass value persists

### Phase 2 Execution
- [ ] Update defaults query in `_create_measure_line()`
- [ ] Add missing default applications for Windows (4 fields)
- [ ] Add missing default applications for SGD (5 fields)
- [ ] Add missing default applications for Swing Doors (7 fields)
- [ ] Add missing default applications for Specialty Doors (7 fields)
- [ ] Test all product types with defaults set
- [ ] Verify PDF shows all defaults
- [ ] Test line items without defaults still work

### Phase 3 Execution
- [ ] User decides Option A, B, or C
- [ ] Create migration script based on decision
- [ ] Test in development
- [ ] Run in production
- [ ] Verify no functionality broken

### Phase 4 Execution
- [ ] Update all documentation
- [ ] Code review for comments
- [ ] Update README

---

## Rollback Plan

### If Phase 1 Fails:
```sql
ALTER TABLE measure_sheets
DROP COLUMN spec_door_same_tempered_glass,
DROP COLUMN default_spec_door_same_tempered_glass;
```

### If Phase 2 Fails:
- Revert code changes via git
- No database changes in this phase

### If Phase 3 Fails:
- If dropped columns: Restore from backup (no data to migrate back)
- If documented only: Revert comments

---

## Timeline Estimate

| Phase | Tasks | Estimated Time |
|-------|-------|----------------|
| Phase 1 | Add tempered_glass fields | 1-2 hours |
| Phase 2 | Complete default applications | 3-4 hours |
| Phase 3 | Clean up dead code | 1-2 hours |
| Phase 4 | Update documentation | 1-2 hours |
| **Total** | | **6-10 hours** |

---

## Next Steps

1. **User Decision:** Review this plan and approve Phase 1
2. **Execute Phase 1:** Fix immediate blocker
3. **User Decision:** Approve Phase 2
4. **Execute Phase 2:** Complete default applications
5. **User Decision:** Choose Option A, B, or C for Phase 3
6. **Execute remaining phases**

---

## Questions for User

1. **Phase 1:** Approve adding spec_door tempered_glass fields?
2. **Phase 2:** Approve completing all default applications?
3. **Phase 3:** Which option?
   - **Option A:** Remove unused columns (recommended)
   - **Option B:** Keep but document
   - **Option C:** Fully implement (not recommended)

---

**Ready to proceed with Phase 1?**
