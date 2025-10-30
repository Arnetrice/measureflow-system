# WindowDefaults Support for STH_ERP_V2

## Overview

This implementation adds clean, DRY, and ERP-aligned support for storing window-level defaults (same frame color, same vendor, same glass color) for each measure sheet in STH_ERP_V2.

## Features

- **SQLAlchemy ORM Models**: Clean model definitions with proper relationships
- **Database Operations**: Full CRUD operations for window defaults
- **Relationship Support**: One-to-one relationship with MeasureSheet
- **Migration Script**: SQL script to create the window_defaults table
- **Test Suite**: Comprehensive testing for models and database operations

## Files Created

### Models
- `models/window_defaults.py` - WindowDefaults SQLAlchemy model
- `models/measure_sheet.py` - MeasureSheet SQLAlchemy model with relationship
- `models/__init__.py` - Updated to export new models

### Database Operations
- `src/core/database/window_defaults_db.py` - Database operations class

### Migration
- `migrations/create_window_defaults_table.sql` - SQL migration script

### Testing
- `test_window_defaults.py` - Test script for the implementation

## Database Schema

### window_defaults Table

```sql
CREATE TABLE window_defaults (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL UNIQUE,
    same_frame_color BOOLEAN DEFAULT NULL,
    same_vendor BOOLEAN DEFAULT NULL,
    same_glass_color BOOLEAN DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    INDEX idx_measure_sheet_id (measure_sheet_id)
);
```

## Model Relationships

```python
# WindowDefaults model
class WindowDefaults(Base):
    __tablename__ = "window_defaults"
    
    id = Column(Integer, primary_key=True, index=True)
    measure_sheet_id = Column(Integer, ForeignKey("measure_sheets.measure_sheet_id"), unique=True)
    
    same_frame_color = Column(Boolean, default=None)
    same_vendor = Column(Boolean, default=None)
    same_glass_color = Column(Boolean, default=None)
    
    # Relationship to MeasureSheet
    measure_sheet = relationship("MeasureSheet", back_populates="window_defaults")

# MeasureSheet model (updated)
class MeasureSheet(Base):
    __tablename__ = "measure_sheets"
    
    # ... existing fields ...
    
    # Relationships
    window_defaults = relationship("WindowDefaults", back_populates="measure_sheet", uselist=False)
```

## Usage Examples

### Creating Window Defaults

```python
from src.core.database.window_defaults_db import WindowDefaultsDB

db = WindowDefaultsDB()

# Create window defaults for a measure sheet
defaults_data = {
    'same_frame_color': True,
    'same_vendor': False,
    'same_glass_color': True
}

result = db.create_window_defaults(measure_sheet_id=123, defaults=defaults_data)
```

### Retrieving Window Defaults

```python
# Get defaults for a specific measure sheet
defaults = db.get_window_defaults_by_measure_sheet_id(123)

# Get all window defaults with customer info
all_defaults = db.get_all_window_defaults()
```

### Updating Window Defaults

```python
# Update existing defaults
updated_data = {
    'same_frame_color': False,
    'same_vendor': True,
    'same_glass_color': True
}

result = db.update_window_defaults(measure_sheet_id=123, defaults=updated_data)
```

### Using SQLAlchemy Models

```python
from models import WindowDefaults, MeasureSheet

# Create a new window defaults instance
window_defaults = WindowDefaults(
    measure_sheet_id=123,
    same_frame_color=True,
    same_vendor=False,
    same_glass_color=True
)

# Access the related measure sheet
measure_sheet = window_defaults.measure_sheet
```

## Installation

1. **Run the Migration Script**:
   ```bash
   mysql -u your_user -p your_database < migrations/create_window_defaults_table.sql
   ```

2. **Test the Implementation**:
   ```bash
   python test_window_defaults.py
   ```

3. **Import in Your Code**:
   ```python
   from models import WindowDefaults, MeasureSheet
   from src.core.database.window_defaults_db import WindowDefaultsDB
   ```

## Testing

Run the test script to verify the implementation:

```bash
python test_window_defaults.py
```

The test script will:
- ✅ Test SQLAlchemy model creation
- ✅ Test database connection
- ✅ Test CRUD operations
- ✅ Test table creation
- ✅ Verify relationships

## Benefits

1. **DRY Principle**: Centralized storage for window defaults
2. **ERP Alignment**: Follows enterprise patterns for data management
3. **Scalability**: Easy to extend with additional default fields
4. **Data Integrity**: Foreign key constraints and unique constraints
5. **Performance**: Indexed foreign key for fast lookups
6. **Maintainability**: Clean separation of concerns

## Future Enhancements

- Add door defaults support (similar structure)
- Add validation rules for default combinations
- Add bulk operations for multiple measure sheets
- Add audit logging for default changes
- Add API endpoints for frontend integration

## Dependencies

- SQLAlchemy (for ORM)
- PyMySQL (for MySQL connection)
- Python 3.8+ (for type hints and modern features)

## Contributing

When adding new features to WindowDefaults:

1. Update the model in `models/window_defaults.py`
2. Add corresponding database operations in `src/core/database/window_defaults_db.py`
3. Update the migration script if needed
4. Add tests to `test_window_defaults.py`
5. Update this README with new features 