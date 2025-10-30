# STH_ERP - SQL Server Database Migration

## Overview
STH_ERP has been migrated from pyodbc to pymssql for improved deployment compatibility and simplified setup.

## Migration Summary

### ✅ What Changed
- **Database Driver**: Switched from `pyodbc` to `pymssql`
- **Connection Strings**: Updated to use `mssql+pymssql://` format
- **Authentication**: Now uses SQL Server Authentication instead of Windows Authentication
- **Dependencies**: Removed ODBC driver requirements

### 🔧 Benefits
- **Simpler Deployment**: No ODBC drivers needed
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **Cloud Ready**: Better suited for Railway and other cloud platforms
- **Lighter Weight**: Fewer system dependencies

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Copy `env_template.txt` to `.env` and update with your database settings:
```bash
cp env_template.txt .env
```

Edit `.env` with your SQL Server credentials:
```env
DB_SERVER=localhost\\SQLEXPRESS
DB_NAME=STH_ERP
DB_USERNAME=sa
DB_PASSWORD=your-password
```

### 3. Test Connection
Run the migration test script:
```bash
python test_pymssql_migration.py
```

## Database Configuration

### Local Development
- **Server**: `localhost\\SQLEXPRESS`
- **Database**: `STH_ERP`
- **Username**: `sa` (or your SQL Server account)
- **Password**: Your SQL Server password

### Railway/Production
Update environment variables in Railway dashboard:
```env
DB_SERVER=your-railway-sql-server.railway.app
DB_NAME=your-database-name
DB_USERNAME=your-username
DB_PASSWORD=your-password
```

## Key Files Updated

### Database Configuration
- `src/core/database/config.py` - Updated connection string format
- `src/core/database/measure_sheet_db.py` - Migrated to SQLAlchemy engine
- `Suite/db/engine.py` - Updated for pymssql

### Test Files
- `Tests/test_connection.py` - Updated connection testing
- `Tests/test_direct.py` - Direct pymssql connection test
- `check_column_types.py` - Updated for SQLAlchemy

### Configuration
- `requirements.txt` - Replaced pyodbc with pymssql
- `env_template.txt` - Added database configuration variables
- `main.py` - Removed hardcoded database settings

## Troubleshooting

### Connection Issues
1. **Verify SQL Server is running**
2. **Check credentials in .env file**
3. **Ensure pymssql is installed**: `pip install pymssql`
4. **Test direct connection**: `python Tests/test_direct.py`

### Authentication Issues
- pymssql requires SQL Server Authentication
- Windows Authentication is not supported
- Use a SQL Server account (like 'sa') with password

### Railway Deployment
- Set environment variables in Railway dashboard
- Ensure SQL Server is accessible from Railway
- Test connection before deploying

## Testing

### Running Tests
The project includes a comprehensive test suite in the `tests/` directory.

#### Quick Test Commands
```bash
# Run all tests
python run_tests.py

# Run specific test file
python run_tests.py test_api_basic.py

# Run tests with pytest directly
python -m pytest tests/ -v
```

#### Test Categories
- **API Tests** (`test_api_basic.py`) - Test API endpoints and responses
- **Database Tests** (`test_database.py`) - Test database connections and operations
- **Integration Tests** - Test full workflow scenarios

#### Test Structure
```
tests/
├── __init__.py              # Makes tests a Python package
├── README.md               # Test documentation
├── test_api_basic.py       # Basic API tests
└── test_database.py        # Database connection tests
```

### Adding New Tests
1. Create test files in the `tests/` directory
2. Follow the naming convention: `test_*.py`
3. Use descriptive test function names
4. Include proper assertions and error handling

## Migration Notes

### What Was Preserved
- All SQL queries remain unchanged
- Business logic intact
- API endpoints unchanged
- Database schema unchanged

### What Changed
- Connection string format
- Authentication method
- Database driver
- Error handling patterns

## Testing

Run the comprehensive test suite:
```bash
# Test pymssql migration
python test_pymssql_migration.py

# Test database connection
python Tests/test_connection.py

# Test measure sheet functionality
python Tests/test_measure_data.py
```

## Support

For issues with the migration:
1. Check the test output for specific errors
2. Verify environment variables are set correctly
3. Ensure SQL Server is accessible
4. Test with direct pymssql connection first 