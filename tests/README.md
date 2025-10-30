# STH_ERP_V2 Tests

This directory contains all test files for the STH_ERP_V2 application.

## Test Categories

### API Tests
- Test API endpoints and responses
- Test database operations
- Test validation logic

### Integration Tests
- Test full workflow scenarios
- Test database connections
- Test email and PDF generation

### Unit Tests
- Test individual functions and classes
- Test data validation
- Test utility functions

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_api.py

# Run tests with verbose output
python -m pytest tests/ -v
```

## Test File Naming Convention

- `test_*.py` - Test files
- `test_*_api.py` - API tests
- `test_*_db.py` - Database tests
- `test_*_validation.py` - Validation tests

## Best Practices

1. **Keep tests isolated** - Each test should be independent
2. **Use descriptive names** - Test names should clearly describe what they test
3. **Clean up after tests** - Remove any test data created during tests
4. **Mock external dependencies** - Don't rely on external services in tests
5. **Test both success and failure cases** - Cover edge cases and error conditions
