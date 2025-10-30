# Diagnostic Plan - Validation Issues

## The Real Problem

The validation logic in `validation.js` appears CORRECT. The issue is that **what's in the database** doesn't match **what's in `window.lineItems`** when you try to submit.

### Evidence:
1. Database shows line 6: `fin_flange = 'Flange'` (has value)
2. Error says: "fin_flange is required for Windows line item 6" (thinks it's missing)
3. Conclusion: `window.lineItems[5].fin_flange` must be empty/null when validation runs

### Root Cause Possibilities:

#### 1. **Data not loading from API properly**
- API returns line items
- Line items populate `window.lineItems`
- But some fields are missing or not mapped correctly
- When validation runs, it checks `window.lineItems` which has incomplete data

#### 2. **Field updates not updating window.lineItems**
- User loads measure sheet (data loads correctly)
- User updates a field in the UI
- The update saves to database successfully
- BUT `window.lineItems` array doesn't update
- When validation runs, it checks stale data in `window.lineItems`

#### 3. **Field name mismatches**
- Database column: `fin_flange`
- API returns: `fin_flange`
- HTML field: `data-field-id="line-item-{id}-finFlange"` (camelCase?)
- window.lineItems: `finFlange` instead of `fin_flange`?

## Diagnostic Steps

### Step 1: Check what validation actually receives
Add console.log to validation.js before validation runs:
```javascript
function validateFormData(formData) {
    console.log('🔍 VALIDATION DEBUG - Full formData:', formData);
    console.log('🔍 Line items being validated:', formData.line_items);

    // Show line 6 specifically
    const line6 = formData.line_items.find(item => item.line_item_number === 6);
    console.log('🔍 Line 6 data:', line6);

    // existing validation code...
}
```

### Step 2: Check what's in window.lineItems
Before clicking submit, open browser console and run:
```javascript
console.log('window.lineItems:', window.lineItems);
const line6 = window.lineItems.find(item => item.line_item_number === 6);
console.log('Line 6 in window.lineItems:', line6);
```

### Step 3: Compare API response vs window.lineItems
Check Network tab:
- Find the API call that loads line items
- Check the JSON response for line 6
- Compare `fin_flange` value in JSON vs what's in `window.lineItems`

## Expected Findings

If Root Cause #1 (API mapping issue):
- API JSON will show `fin_flange: 'Flange'`
- But `window.lineItems[5].fin_flange` will be undefined/null
- **Fix:** Update API mapping or frontend data loading

If Root Cause #2 (Stale data in window.lineItems):
- Initial load shows correct data
- After edits, `window.lineItems` doesn't update
- **Fix:** Ensure `updateLineItem()` function updates `window.lineItems` array

If Root Cause #3 (Field name mismatch):
- Database/API uses `fin_flange`
- Frontend uses `finFlange`
- Validation looks for `fin_flange` but can't find it
- **Fix:** Standardize field names (use snake_case everywhere)

## Next Action

**STOP coding changes to validation.js** - the validation logic is likely correct.

**START debugging** - we need to see what data validation is actually receiving when you click submit.

**Can you:**
1. Load measure sheet 1080
2. Open browser console (F12)
3. Type: `console.log('Line 6:', window.lineItems.find(item => item.line_item_number === 6))`
4. Send me the output
5. Then try to submit and send me the console output from the validation debug logs
