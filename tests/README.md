# Test Suite

Comprehensive test suite for the Computer Vision Automation Framework.

## Test Structure

- `test_vision.py` - Tests for computer vision modules (template matching, OCR, image processing)
- `test_automation.py` - Tests for automation modules (UI interaction, session management, window management)
- `test_database.py` - Tests for database operations (connection pooling, task repository)
- `test_state_machine.py` - Tests for state machine logic and state transitions
- `test_utils.py` - Tests for utility modules (validators, process monitor, memory manager, error handler)
- `test_workers.py` - Tests for worker nodes and task execution
- `conftest.py` - Shared pytest fixtures and configuration

## Running Tests

### Install Test Dependencies

```bash
pip install -r requirements-test.txt
```

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test File

```bash
pytest tests/test_vision.py -v
pytest tests/test_automation.py -v
pytest tests/test_database.py -v
```

### Run Specific Test Class

```bash
pytest tests/test_vision.py::TestTemplateMatcher -v
```

### Run Specific Test Function

```bash
pytest tests/test_vision.py::TestTemplateMatcher::test_load_template_success -v
```

### Run with Coverage

```bash
pytest tests/ --cov=src --cov-report=html
```

## Test Coverage

The test suite covers:

- **Vision Module**: Template matching, screenshot capture, OCR text extraction, image processing
- **Automation Module**: UI interactions, session management, window management, popup handling
- **Database Module**: Connection pooling, task CRUD operations, transaction management
- **State Machine**: State detection, state transitions, state handlers
- **Utilities**: Input validation, process monitoring, memory management, error handling
- **Workers**: Worker node lifecycle, task execution, progress monitoring

## Mocking

Tests use extensive mocking to avoid:
- Actual system interactions (mouse/keyboard)
- Real database connections
- File system operations
- Process monitoring

This ensures tests run quickly and reliably without external dependencies.

## Fixtures

Common fixtures are defined in `conftest.py`:
- `temp_dir` - Temporary directory for test files
- `sample_image` - Sample RGB image array
- `sample_grayscale_image` - Sample grayscale image array
- `mock_database_connection` - Mock database connection and cursor
- `mock_db_manager` - Mock database manager

## Notes

- All tests are designed to be generic and not tied to any specific application
- Tests use pytest fixtures for setup and teardown
- Time-based operations are mocked to speed up test execution
- Tests follow the sanitized terminology (tasks instead of accounts, progress instead of level)

