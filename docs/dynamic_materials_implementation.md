# Dynamic Materials Implementation

## Overview

This implementation replaces hardcoded material dropdown values with dynamic data fetched from the database. The system provides fallback values if the database is unavailable.

## Files Created/Modified

### 1. Database Utilities
**File:** `src/core/database/materials_db.py`

**Functions:**
- `get_distinct_frame_materials()` - Get materials from database (fully async)
- `get_material_fallback()` - Centralized fallback logic
- `get_material_categories()` - Get material categories (async)
- `get_materials_for_dropdown()` - Convenience function with fallback (async)

**Features:**
- Filters by product category (window/door)
- Returns fallback values if database query fails
- Fully async operations throughout
- DRY principle with centralized fallback logic

### 2. API Routes
**File:** `routes/materials.py`

**Endpoints:**
- `GET /materials/frame?for_type=window` - General materials endpoint
- `GET /materials/frame/window` - Window-specific materials
- `GET /materials/frame/door` - Door-specific materials
- `GET /materials/categories` - Material categories for dynamic UI filtering

**Features:**
- Error handling with fallback values
- Type filtering (window/door)
- Consistent response format
- DRY principle with centralized fallback logic

### 3. Main Application
**File:** `main.py`

**Changes:**
- Added materials router registration
- Integrated with existing FastAPI app

### 4. Frontend Template
**File:** `templates/order_sheet.html`

**Changes:**
- Removed hardcoded material options
- Added dynamic material loading JavaScript
- Fallback to hardcoded values if API fails

**JavaScript Functions:**
- `loadMaterials()` - Fetches materials from API
- `populateMaterialDropdown()` - Populates dropdown with materials

## Database Schema Requirements

The implementation expects a `product_lines` table with:
- `frame_material` column (VARCHAR/TEXT)
- `product_category` column (VARCHAR/TEXT) with values 'Window' or 'Door'

## Usage

### API Endpoints

```bash
# Get window materials
GET /materials/frame/window

# Get door materials  
GET /materials/frame/door

# Get materials with type filter
GET /materials/frame?for_type=window

# Get material categories
GET /materials/categories
```

### Frontend Integration

The materials are automatically loaded when the page loads:

```javascript
// Materials are loaded on DOMContentLoaded
loadMaterials();

// Fallback values if API fails
['Vinyl', 'Aluminum']
```

## Error Handling

1. **Database Connection Failure**: Returns fallback materials
2. **API Endpoint Failure**: JavaScript falls back to hardcoded values
3. **Empty Results**: Returns default materials list

## Benefits

1. **DRY Principle**: Centralized material fetching logic and fallback values
2. **Expandability**: Easy to add more material types and categories
3. **Reliability**: Fallback values ensure UI always works
4. **Performance**: Optimized database queries with proper async support
5. **Maintainability**: Single source of truth for materials and categories
6. **Consistency**: All routes return consistent response types

## Future Enhancements

1. **Caching**: Add Redis/memory caching for materials
2. **Pydantic Models**: Add proper response models
3. **Material Categories**: Support for different material types
4. **Cost Modifiers**: Include pricing information
5. **Display Names**: Support for user-friendly material names

## Testing

Run the test script to verify API endpoints:

```bash
python test_materials_api.py
```

## Database Setup

If the `product_lines` table doesn't exist, create it with:

```sql
CREATE TABLE product_lines (
    id INT PRIMARY KEY AUTO_INCREMENT,
    frame_material VARCHAR(50),
    product_category VARCHAR(20),
    -- other columns as needed
);

-- Insert sample data
INSERT INTO product_lines (frame_material, product_category) VALUES
('Vinyl', 'Window'),
('Aluminum', 'Window'),
('Vinyl', 'Door'),
('Aluminum', 'Door');
``` 