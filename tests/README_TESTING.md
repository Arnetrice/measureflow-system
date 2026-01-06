# STH ERP - Automated Test Suite

## 📋 Overview

Comprehensive pytest-based test suite for the STH ERP Measure Sheet Management System. This suite automates all 40+ manual test cases covering basic functionality, validation, dashboard reporting, status transitions, and more.

---

## 🚀 Quick Start

### 1. **Install Dependencies**

```bash
pip install -r tests/requirements-test.txt
```

### 2. **Set Environment Variables**

Create a `.env` file in the project root:

```env
BASE_URL=http://localhost:8000
AUTH_USER=test_user
AUTH_PASS=test_password
```

### 3. **Start the Application**

```bash
python start_server.py
```

### 4. **Run Tests**

```bash
# Run all tests
pytest

# Run with HTML report
pytest --html=report.html --self-contained-html

# Run specific test file
pytest tests/test_basic_functionality.py

# Run tests by marker
pytest -m smoke
pytest -m validation
pytest -m dashboard

# Run in parallel (faster)
pytest -n auto
```

---

## 📂 Test Structure

```
tests/
├── conftest.py                      # Shared fixtures and configuration
├── test_basic_functionality.py      # Tests 1-5: Create, finalize, submit
├── test_validation_errors.py        # Tests 6-10: Validation rules
├── test_dashboard_reporting.py      # Tests 11-15: Dashboard & stats
├── test_status_transitions.py       # Tests 16-20: Status workflows
├── test_edge_cases.py              # Tests 21-25: Edge cases & stress
├── test_backup_restore.py          # Tests 26-30: Backup operations
├── test_integration_workflow.py    # Tests 31-35: End-to-end workflows
├── test_api_integrity.py           # Tests 36-40: API validation
├── requirements-test.txt           # Test dependencies
└── README_TESTING.md              # This file
```

---

## 🏷️ Test Markers

Organize and filter tests using markers:

| Marker | Description | Example |
|--------|-------------|---------|
| `smoke` | Quick validation tests | `pytest -m smoke` |
| `regression` | Full regression suite | `pytest -m regression` |
| `integration` | End-to-end workflows | `pytest -m integration` |
| `validation` | Input validation tests | `pytest -m validation` |
| `dashboard` | Dashboard & reporting | `pytest -m dashboard` |
| `backup` | Backup/restore tests | `pytest -m backup` |
| `slow` | Long-running tests | `pytest -m "not slow"` |

---

## 📊 Test Coverage Map

### **Basic Functionality** (Tests 1-5)
- ✅ Create new measure sheet (Draft status)
- ✅ Finalize initial measure sheet
- ✅ Access final measure (auto In Progress)
- ✅ Save final measurements as draft
- ✅ Submit complete final measurements

### **Validation & Errors** (Tests 6-10)
- ✅ Prevent access to non-finalized sheets
- ✅ Required field validation (width, height, stucco, fin/flange)
- ✅ Track depth validation for SGD
- ✅ Frame depth validation for doors
- ✅ Leg height validation for Shape units

### **Dashboard & Reporting** (Tests 11-15)
- ✅ Dashboard statistics accuracy
- ✅ Progress bar calculations
- ✅ Status history API
- ✅ Filter by initial/final status
- ✅ Recent activity table

### **Status Transitions** (Tests 16-20)
- ✅ Prevent invalid transitions
- ✅ Enforce workflow (In Progress required)
- ✅ Retry after rejection
- ✅ Concurrent access handling
- ✅ Duplicate submission prevention

### **Additional Coverage**
- Tests 21-40 cover edge cases, backup/restore, integration workflows, and API integrity

---

## 🎯 Running Specific Test Scenarios

### Smoke Tests (Quick Validation)
```bash
pytest -m smoke -v
```

### Full Regression Suite
```bash
pytest -m regression --html=regression_report.html
```

### Dashboard Tests Only
```bash
pytest tests/test_dashboard_reporting.py -v
```

### Parallel Execution (4 workers)
```bash
pytest -n 4
```

### With Coverage Report
```bash
pytest --cov=src --cov-report=html --cov-report=term
```

---

## 📈 Reporting

### **HTML Report**
```bash
pytest --html=test_report.html --self-contained-html
```
Opens `test_report.html` in browser for detailed results.

### **JSON Report**
```bash
pytest --json-report --json-report-file=results.json
```

### **Allure Report** (Advanced)
```bash
pytest --alluredir=allure-results
allure serve allure-results
```

---

## 🔧 Configuration

### **pytest.ini**
Main pytest configuration:
- Test discovery patterns
- Markers
- Logging settings
- Coverage settings

### **conftest.py**
Shared fixtures:
- `base_url` - API base URL
- `api_headers` - Common HTTP headers
- `test_customer_data` - Sample customer data
- `created_measure_sheet` - Auto-created test measure
- `finalized_measure_sheet` - Finalized test measure
- `measure_with_final_measurements` - Completed measure

---

## 🐛 Troubleshooting

### Tests Failing to Connect
```bash
# Verify server is running
curl http://localhost:8000/api/dashboard/stats

# Check BASE_URL in .env
echo $BASE_URL  # or `echo %BASE_URL%` on Windows
```

### Database State Issues
```bash
# Clean test data (if cleanup implemented)
python -c "from tests.conftest import cleanup_test_data; cleanup_test_data()"
```

### Import Errors
```bash
# Ensure project root is in PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # Linux/Mac
set PYTHONPATH=%PYTHONPATH%;%CD%         # Windows
```

---

## 📝 Writing New Tests

### Template
```python
import pytest
import requests

class TestMyFeature:
    """Test suite for my feature"""
    
    @pytest.mark.smoke
    def test_my_scenario(self, base_url, api_headers):
        """Test description"""
        # Arrange
        payload = {"key": "value"}
        
        # Act
        response = requests.post(
            f"{base_url}/api/endpoint",
            json=payload,
            headers=api_headers
        )
        
        # Assert
        assert response.status_code == 200
        assert response.json().get("success") == True
```

### Best Practices
1. Use descriptive test names: `test_what_when_expected`
2. Follow AAA pattern: Arrange, Act, Assert
3. Use fixtures for setup/teardown
4. Add markers for categorization
5. Include docstrings explaining the test
6. Parametrize similar tests with `@pytest.mark.parametrize`

---

## 🚦 CI/CD Integration

### GitHub Actions Example
```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pip install -r tests/requirements-test.txt
      - run: pytest -m "smoke or regression" --html=report.html
      - uses: actions/upload-artifact@v3
        with:
          name: test-report
          path: report.html
```

---

## 📞 Support

For questions or issues:
1. Check test logs: `pytest -v --tb=long`
2. Review test documentation in each test file
3. Consult STATUS_MANAGEMENT_IMPLEMENTATION.md for feature details

---

**Last Updated:** January 2025  
**Test Coverage:** 40+ test scenarios  
**Framework:** pytest 7.4+  
**Python Version:** 3.10+











