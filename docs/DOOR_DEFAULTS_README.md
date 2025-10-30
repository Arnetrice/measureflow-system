# DoorDefaults Support for STH_ERP_V2

## Overview

This implementation adds clean, DRY, and ERP-aligned support for storing door-level defaults (same frame color, vendor, door type, hinge side, threshold type, weather stripping) for each measure sheet in STH_ERP_V2, with **soft delete functionality** for data integrity.

## Features

- **SQLAlchemy ORM Models**: Clean model definitions with proper relationships
- **Database Operations**: Full CRUD operations for door defaults with soft delete support
- **Relationship Support**: One-to-one relationship with MeasureSheet
- **Migration Script**: SQL script to create the door_defaults table with soft delete
- **Test Suite**: Comprehensive testing for models, database operations, and soft delete functionality
- **API Endpoints**: Full REST API with Pydantic validation
- **Soft Delete**: Enterprise-grade soft delete with restore functionality

## Files Created

### Models
- `models/door_defaults.py` - DoorDefaults SQLAlchemy model
- `models/measure_sheet.py` - Updated MeasureSheet model with door_defaults relationship
- `models/__init__.py` - Updated to export DoorDefaults

### Database Operations
- `src/core/database/door_defaults_db.py` - Database operations class with soft delete

### Migration
- `migrations/create_door_defaults_table.sql` - SQL migration script with soft delete

### API Layer
- `schemas/door_defaults.py` - Pydantic schemas for API validation
- `routes/door_defaults.py` - FastAPI routes with soft delete endpoints

### Testing
- `test_door_defaults.py` - Test script for models and database operations
- `test_door_defaults_api.py` - Test script for API endpoints

## Database Schema

### door_defaults Table

```sql
CREATE TABLE door_defaults (
    id INT AUTO_INCREMENT PRIMARY KEY,
    measure_sheet_id INT NOT NULL UNIQUE,
    same_frame_color BOOLEAN DEFAULT NULL,
    same_vendor BOOLEAN DEFAULT NULL,
    same_door_type BOOLEAN DEFAULT NULL,
    same_hinge_side BOOLEAN DEFAULT NULL,
    same_threshold_type BOOLEAN DEFAULT NULL,
    same_weather_stripping BOOLEAN DEFAULT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
    INDEX idx_measure_sheet_id (measure_sheet_id),
    INDEX idx_is_deleted (is_deleted)
);
```

## Model Relationships

```python
# DoorDefaults model
class DoorDefaults(Base):
    __tablename__ = "door_defaults"
    
    id = Column(Integer, primary_key=True, index=True)
    measure_sheet_id = Column(Integer, ForeignKey("measure_sheets.measure_sheet_id"), unique=True)
    
    # Door-specific default fields
    same_frame_color = Column(Boolean, default=None)
    same_vendor = Column(Boolean, default=None)
    same_door_type = Column(Boolean, default=None)
    same_hinge_side = Column(Boolean, default=None)
    same_threshold_type = Column(Boolean, default=None)
    same_weather_stripping = Column(Boolean, default=None)
    
    # Relationship to MeasureSheet
    measure_sheet = relationship("MeasureSheet", back_populates="door_defaults")

# MeasureSheet model (updated)
class MeasureSheet(Base):
    __tablename__ = "measure_sheets"
    
    # ... existing fields ...
    
    # Relationships
    window_defaults = relationship("WindowDefaults", back_populates="measure_sheet", uselist=False)
    door_defaults = relationship("DoorDefaults", back_populates="measure_sheet", uselist=False)
```

## Soft Delete Functionality

### Key Features:
- **Soft Delete by Default**: Records are marked as deleted (`is_deleted = TRUE`) rather than physically removed
- **Restore Capability**: Soft-deleted records can be restored
- **Query Filtering**: Normal queries exclude soft-deleted records
- **Include Deleted Option**: Special queries can include soft-deleted records
- **Hard Delete Option**: Physical deletion available when needed

### Database Operations:
```python
# Soft delete (default)
db.delete_door_defaults(measure_sheet_id, hard_delete=False)

# Hard delete
db.delete_door_defaults(measure_sheet_id, hard_delete=True)

# Restore soft-deleted record
db.restore_door_defaults(measure_sheet_id)

# Get all records (excluding soft-deleted)
all_defaults = db.get_all_door_defaults(include_deleted=False)

# Get all records (including soft-deleted)
all_with_deleted = db.get_all_door_defaults(include_deleted=True)
```

## API Endpoints

### REST API with Soft Delete Support:

```bash
# Create door defaults
POST /api/door-defaults/
{
  "measure_sheet_id": 123,
  "same_frame_color": true,
  "same_vendor": false,
  "same_door_type": true,
  "same_hinge_side": false,
  "same_threshold_type": true,
  "same_weather_stripping": false
}

# Get specific defaults
GET /api/door-defaults/123

# Update defaults
PUT /api/door-defaults/123
{
  "same_frame_color": false,
  "same_vendor": true
}

# Soft delete (default)
DELETE /api/door-defaults/123

# Hard delete
DELETE /api/door-defaults/123?hard_delete=true

# Restore soft-deleted defaults
POST /api/door-defaults/123/restore

# Get all defaults (excluding soft-deleted)
GET /api/door-defaults/

# Get all defaults (including soft-deleted)
GET /api/door-defaults/?include_deleted=true
```

## Usage Examples

### Creating Door Defaults

```python
from src.core.database.door_defaults_db import DoorDefaultsDB

db = DoorDefaultsDB()

# Create door defaults for a measure sheet
defaults_data = {
    'same_frame_color': True,
    'same_vendor': False,
    'same_door_type': True,
    'same_hinge_side': False,
    'same_threshold_type': True,
    'same_weather_stripping': False
}

result = db.create_door_defaults(measure_sheet_id=123, defaults=defaults_data)
```

### Soft Delete Operations

```python
# Soft delete a record
result = db.delete_door_defaults(measure_sheet_id=123, hard_delete=False)

# Verify it's soft deleted
defaults = db.get_door_defaults_by_measure_sheet_id(123)  # Returns None

# Get all including soft-deleted
all_with_deleted = db.get_all_door_defaults(include_deleted=True)

# Restore the record
result = db.restore_door_defaults(measure_sheet_id=123)

# Verify restore worked
defaults = db.get_door_defaults_by_measure_sheet_id(123)  # Returns the record
```

### Using SQLAlchemy Models

```python
from models import DoorDefaults, MeasureSheet

# Create a new door defaults instance
door_defaults = DoorDefaults(
    measure_sheet_id=123,
    same_frame_color=True,
    same_vendor=False,
    same_door_type=True,
    same_hinge_side=False,
    same_threshold_type=True,
    same_weather_stripping=False
)

# Access the related measure sheet
measure_sheet = door_defaults.measure_sheet
```

## Installation

1. **Run the Migration Script**:
   ```bash
   mysql -u your_user -p your_database < migrations/create_door_defaults_table.sql
   ```

2. **Test the Implementation**:
   ```bash
   python test_door_defaults.py
   ```

3. **Test the API**:
   ```bash
   python test_door_defaults_api.py
   ```

4. **Import in Your Code**:
   ```python
   from models import DoorDefaults, MeasureSheet
   from src.core.database.door_defaults_db import DoorDefaultsDB
   ```

## Testing

### Database Operations Test:
```bash
python test_door_defaults.py
```

### API Endpoints Test:
```bash
python test_door_defaults_api.py
```

The test scripts will:
- ✅ Test SQLAlchemy model creation
- ✅ Test database connection
- ✅ Test CRUD operations
- ✅ Test soft delete functionality
- ✅ Test restore functionality
- ✅ Test table creation
- ✅ Verify relationships
- ✅ Test API endpoints
- ✅ Test Pydantic schemas

## Benefits

1. **DRY Principle**: Centralized storage for door defaults
2. **ERP Alignment**: Follows enterprise patterns for data management
3. **Data Integrity**: Soft delete prevents accidental data loss
4. **Scalability**: Easy to extend with additional default fields
5. **Performance**: Indexed foreign key for fast lookups
6. **Maintainability**: Clean separation of concerns
7. **Audit Trail**: Soft delete maintains data history
8. **Recovery**: Restore functionality for data recovery

## Soft Delete Advantages

1. **Data Safety**: Prevents accidental permanent data loss
2. **Audit Compliance**: Maintains data history for compliance
3. **Recovery**: Ability to restore accidentally deleted records
4. **Performance**: Faster than hard delete (no cascade operations)
5. **Reporting**: Can include/exclude deleted records in reports
6. **Compliance**: Meets enterprise data retention requirements

## Future Enhancements

- Add door-specific validation rules
- Add bulk operations for multiple measure sheets
- Add audit logging for soft delete operations
- Add data export functionality
- Add door defaults templates
- Add integration with door manufacturers
- Add door defaults analytics

## Dependencies

- SQLAlchemy (for ORM)
- PyMySQL (for MySQL connection)
- FastAPI (for API endpoints)
- Pydantic (for data validation)
- Python 3.8+ (for type hints and modern features)

## Contributing

When adding new features to DoorDefaults:

1. Update the model in `models/door_defaults.py`
2. Add corresponding database operations in `src/core/database/door_defaults_db.py`
3. Update the migration script if needed
4. Add tests to `test_door_defaults.py` and `test_door_defaults_api.py`
5. Update this README with new features
6. Ensure soft delete functionality is maintained 