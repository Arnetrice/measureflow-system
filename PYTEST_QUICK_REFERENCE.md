# Pytest Quick Reference Guide

## 🚀 **Common Commands**

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_basic_functionality.py

# Run specific test
pytest tests/test_basic_functionality.py::TestBasicFunctionality::test_01_create_new_initial_measure_sheet

# Run by marker
pytest -m smoke
pytest -m "smoke or validation"
pytest -m "not slow"

# Run by name pattern
pytest -k "create"
pytest -k "test_validation"

# Stop on first failure
pytest -x

# Stop after N failures
pytest --maxfail=3

# Show detailed output
pytest -v --tb=long

# Quiet mode
pytest -q

# Parallel execution
pytest -n auto        # Auto-detect CPUs
pytest -n 4           # Use 4 workers

# With HTML report
pytest --html=report.html --self-contained-html

# With coverage
pytest --cov=src --cov-report=html

# Rerun only failed tests
pytest --lf           # Last failed
pytest --ff           # Failed first, then others

# Show print statements
pytest -s
```

---

## 🏷️ **Markers**

```bash
pytest -m smoke          # Quick smoke tests
pytest -m regression     # Full regression suite
pytest -m validation     # Validation tests
pytest -m dashboard      # Dashboard tests
pytest -m integration    # Integration tests
pytest -m backup         # Backup/restore tests
pytest -m "not slow"     # Exclude slow tests
```

---

## 📊 **Reporting**

```bash
# HTML Report
pytest --html=report.html --self-contained-html

# Coverage Report
pytest --cov=src --cov-report=html --cov-report=term

# JSON Report
pytest --json-report --json-report-file=results.json

# JUnit XML (for CI/CD)
pytest --junitxml=junit.xml

# Allure Report
pytest --alluredir=allure-results
allure serve allure-results
```

---

## 🔍 **Debugging**

```bash
# Show print statements
pytest -s

# Detailed traceback
pytest --tb=long

# Show local variables
pytest --showlocals

# Drop into debugger on failure
pytest --pdb

# Set breakpoint in test
# Add: import pdb; pdb.set_trace()

# Capture warnings
pytest -W all
```

---

## 📝 **Test Selection**

```bash
# By file
pytest tests/test_basic_functionality.py

# By class
pytest tests/test_basic_functionality.py::TestBasicFunctionality

# By method
pytest tests/test_basic_functionality.py::TestBasicFunctionality::test_01_create_new_initial_measure_sheet

# By marker
pytest -m smoke

# By keyword
pytest -k "create or delete"

# By node ID
pytest tests/test_basic_functionality.py::TestBasicFunctionality[param1]
```

---

## ⚙️ **Configuration**

### **.env File**
```env
BASE_URL=http://localhost:8000
AUTH_USER=test_user
AUTH_PASS=test_password
```

### **pytest.ini**
```ini
[pytest]
minversion = 7.0
testpaths = tests
addopts = -v --strict-markers --color=yes
markers =
    smoke: Quick validation tests
    regression: Full regression suite
```

---

## 🎯 **Assertion Examples**

```python
# Basic assertions
assert value == expected
assert value != unexpected
assert value in collection
assert value not in collection
assert condition is True
assert condition is False

# With messages
assert value == expected, f"Expected {expected}, got {value}"

# Multiple assertions
assert response.status_code == 200
assert "success" in response.json()
assert response.json()["data"] is not None

# Exceptions
with pytest.raises(ValueError):
    function_that_raises()

with pytest.raises(ValueError, match="invalid"):
    function_that_raises()
```

---

## 🔧 **Fixtures**

```python
# Use fixture
def test_something(created_measure_sheet):
    measure_id = created_measure_sheet["measure_sheet_id"]
    # Use measure_id

# Multiple fixtures
def test_multiple(base_url, api_headers, test_customer_data):
    # Use all fixtures

# Fixture scopes
@pytest.fixture(scope="function")  # Default, per test
@pytest.fixture(scope="class")     # Per test class
@pytest.fixture(scope="module")    # Per module
@pytest.fixture(scope="session")   # Once per session
```

---

## 📦 **Parametrization**

```python
@pytest.mark.parametrize("input,expected", [
    (1, 2),
    (2, 4),
    (3, 6),
])
def test_multiply(input, expected):
    assert input * 2 == expected

# Multiple parameters
@pytest.mark.parametrize("width,height", [
    (36.5, 48.0),
    (72.0, 80.0),
])
def test_dimensions(width, height):
    # Test with each combination
```

---

## 🎨 **Test Structure**

```python
import pytest
import requests

class TestFeature:
    """Test suite description"""
    
    @pytest.mark.smoke
    def test_scenario(self, base_url, api_headers):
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
        assert response.json()["success"] == True
```

---

## 🐛 **Common Issues**

### **Import Errors**
```bash
# Add project root to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"  # Linux/Mac
set PYTHONPATH=%PYTHONPATH%;%CD%          # Windows
```

### **Fixture Not Found**
```bash
# Ensure conftest.py exists in tests/
ls tests/conftest.py
```

### **Connection Refused**
```bash
# Start the server
python start_server.py

# Verify it's running
curl http://localhost:8000/api/dashboard/stats
```

---

## 📱 **Windows Shortcuts**

```cmd
# Using run_tests.bat
run_tests.bat              # Interactive menu
run_tests.bat smoke        # Smoke tests
run_tests.bat regression   # Regression tests
run_tests.bat report       # HTML report
run_tests.bat coverage     # Coverage report
run_tests.bat parallel     # Parallel execution
```

---

## 🔄 **CI/CD Integration**

### **GitHub Actions**
```yaml
- name: Run Tests
  run: pytest -m "smoke or regression" --html=report.html
```

### **Azure DevOps**
```yaml
- script: pytest --junitxml=test-results.xml
```

### **Jenkins**
```bash
pytest --junitxml=junit.xml --html=report.html
```

---

## 📈 **Performance**

```bash
# Show 10 slowest tests
pytest --durations=10

# Benchmark tests
pytest --benchmark-only

# Profile tests
pytest --profile
```

---

## 💡 **Tips & Tricks**

```bash
# Dry run (collect tests, don't run)
pytest --collect-only

# Show available fixtures
pytest --fixtures

# Show available markers
pytest --markers

# Cache test results
pytest --cache-show

# Clear cache
pytest --cache-clear

# Run tests that failed last time
pytest --lf

# Run failed tests first, then others
pytest --ff

# Create custom markers
# In pytest.ini:
# markers = custom: description
pytest -m custom
```

---

## 🎓 **Best Practices**

1. **Use descriptive test names**: `test_what_when_expected`
2. **Follow AAA pattern**: Arrange, Act, Assert
3. **One assertion per concept**: Keep tests focused
4. **Use fixtures for setup**: Don't repeat yourself
5. **Add docstrings**: Explain what the test validates
6. **Use markers**: Organize and categorize tests
7. **Parametrize similar tests**: Avoid duplication
8. **Keep tests independent**: No dependencies between tests
9. **Clean up resources**: Use fixtures with cleanup
10. **Meaningful assertions**: Include helpful messages

---

**Quick Start:**
```bash
pytest -m smoke -v --html=report.html --self-contained-html
```

**Full Regression:**
```bash
pytest -m regression -n auto --html=regression_report.html
```

**Coverage Check:**
```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```











