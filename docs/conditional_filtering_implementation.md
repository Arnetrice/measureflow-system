# Conditional Filtering Toggles Implementation

## Overview

This implementation adds conditional filtering toggles to the STH ERP V2 Measure Sheet UI, allowing users to control whether the sheet will contain windows and/or doors. Based on user input, related UI sections dynamically show or hide.

## Features Implemented

### 1. New Toggle Controls
- **Windows Toggle**: "Will this sheet contain any windows?"
- **Doors Toggle**: "Will this sheet contain any doors?"
- Both toggles use the existing Yes/No button styling for consistency

### 2. Conditional Section Visibility
- **Window Defaults Section**: Only visible when Windows = Yes
- **Door Defaults Section**: Only visible when Doors = Yes
- **Manufacturers Section**: Visible when either Windows or Doors = Yes
- **Product Selector Section**: Visible when either Windows or Doors = Yes

### 3. Product Button Control
- **Windows Button**: Disabled when Windows = No
- **Sliding Glass Door Button**: Disabled when Doors = No
- **Swing Door Button**: Disabled when Doors = No
- **Specialty Door Button**: Disabled when Doors = No

### 4. Visual Enhancements
- Smooth fade transitions when showing/hiding sections
- Disabled buttons are grayed out and non-clickable
- Consistent styling with existing UI elements

## Technical Implementation

### Database Changes

#### New Fields Added to `measure_sheets` Table
```sql
ALTER TABLE measure_sheets 
ADD COLUMN contains_windows BOOLEAN DEFAULT TRUE,
ADD COLUMN contains_doors BOOLEAN DEFAULT TRUE;
```

#### Migration File
- `migrations/add_conditional_filtering_fields.sql`

### Model Updates

#### MeasureSheet Model (`models/measure_sheet.py`)
```python
# Conditional filtering toggles
contains_windows = Column(Boolean, default=True)
contains_doors = Column(Boolean, default=True)
```

### Schema Updates

#### MeasureSheet Schema (`schemas/measure_sheet.py`)
```python
# Conditional filtering toggles
contains_windows: Optional[bool] = True
contains_doors: Optional[bool] = True
```

### UI Changes

#### HTML Template (`templates/order_sheet.html`)
- Added new "Sheet Content" section with two toggles
- Wrapped conditional sections with `conditional-section` class
- Added CSS for smooth transitions

#### JavaScript Functions
- `toggleConditionalSection()`: Handles section visibility
- `updateProductButtons()`: Controls button states
- Enhanced `initializeYesNoToggles()`: Handles new toggle logic

### Database Layer Updates

#### MeasureSheetDB (`src/core/database/measure_sheet_db.py`)
- Updated `_create_measure_sheet()` to store toggle values
- Updated `get_measure_sheet_by_id()` to retrieve toggle values
- Added proper boolean conversion for database storage

## Usage

### Setting Up the Database
1. Run the migration to add the new fields:
   ```sql
   -- Execute migrations/add_conditional_filtering_fields.sql
   ```

### Using the Feature
1. Navigate to the Order Sheet interface
2. Find the "Sheet Content" section below the Status field
3. Use the toggles to specify whether the sheet contains windows and/or doors
4. Observe how sections and buttons dynamically show/hide based on selections

### Testing
Run the test script to verify functionality:
```bash
python test_conditional_filtering.py
```

## File Structure

```
Projects/STH_ERP_V2/
├── models/
│   └── measure_sheet.py (updated)
├── schemas/
│   ├── measure_sheet.py (new)
│   └── __init__.py (updated)
├── templates/
│   └── order_sheet.html (updated)
├── src/core/database/
│   └── measure_sheet_db.py (updated)
├── migrations/
│   └── add_conditional_filtering_fields.sql (new)
├── docs/
│   └── conditional_filtering_implementation.md (new)
└── test_conditional_filtering.py (new)
```

## Benefits

1. **Improved User Experience**: Users only see relevant sections
2. **Reduced Cognitive Load**: Less clutter when sections aren't needed
3. **Data Integrity**: Ensures only applicable data is collected
4. **Consistent Design**: Matches existing UI patterns
5. **Future-Proof**: Easy to extend for additional product types

## Future Enhancements

1. **Persistence**: Save toggle state on form save/load
2. **Advanced Transitions**: Add slide animations
3. **Validation**: Prevent form submission when no products are selected
4. **Analytics**: Track which sections are most commonly used
5. **Templates**: Pre-configured toggle states for common scenarios

## Troubleshooting

### Common Issues

1. **Sections not hiding/showing**: Check JavaScript console for errors
2. **Database errors**: Ensure migration has been run
3. **Styling issues**: Verify CSS classes are properly applied
4. **Button states**: Check that toggle event handlers are working

### Debug Steps

1. Open browser developer tools
2. Check console for JavaScript errors
3. Verify database connection and schema
4. Test toggle functionality manually
5. Validate form data submission

## Contributing

When making changes to this feature:

1. Update the database migration if schema changes
2. Test the UI functionality manually
3. Run the test script to verify API endpoints
4. Update documentation as needed
5. Ensure backward compatibility with existing data 