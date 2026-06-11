# Development Guidelines

## Code Standards

### Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for Python code formatting.

**Automatic Formatting:**
```bash
# Format code with Black
black app/ scripts/ tests/

# Check code quality with Flake8
flake8 app/ scripts/ tests/

# Lint with Pylint
pylint app/ scripts/
```

### Naming Conventions

- **Files**: `snake_case.py`
- **Functions**: `snake_case()`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`
- **Variables**: `snake_case`

### Documentation

All functions and classes should have docstrings:

```python
def process_portfolio_data(filepath: str, year: int) -> pd.DataFrame:
    """
    Process portfolio data from Excel file.
    
    Args:
        filepath (str): Path to the Excel file
        year (int): Financial year for filtering
        
    Returns:
        pd.DataFrame: Cleaned and processed portfolio data
        
    Raises:
        FileNotFoundError: If the file does not exist
        ValueError: If year is invalid
    """
```

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_app.py -v

# Run with coverage
pytest --cov=app tests/ -v
```

### Writing Tests

Create test files in `tests/` directory with `test_*.py` naming:

```python
import pytest
from app.main import process_data

def test_process_data_valid_input():
    """Test process_data with valid input."""
    result = process_data("sample_data.csv")
    assert result is not None
    assert len(result) > 0

def test_process_data_invalid_file():
    """Test process_data with invalid file."""
    with pytest.raises(FileNotFoundError):
        process_data("nonexistent.csv")
```

## Streamlit Best Practices

### Performance Optimization

```python
import streamlit as st

# Cache data loading
@st.cache_data
def load_data(filepath: str):
    """Load and cache data."""
    return pd.read_csv(filepath)

# Cache resource (connections, models)
@st.cache_resource
def get_database_connection():
    """Get and cache database connection."""
    return create_connection()
```

### UI/UX Guidelines

- Use `st.columns()` for layouts
- Provide helpful error messages
- Add loading indicators for long operations
- Use consistent styling and colors
- Include input validation

### Performance Tips

- Minimize cache invalidation
- Use `st.sidebar` for filters
- Implement lazy loading for large datasets
- Avoid redundant calculations

## Project Structure Best Practices

```
app/
├── __init__.py
├── main.py              # Entry point
├── pages/               # Multi-page apps
│   ├── page1.py
│   └── page2.py
├── components/          # Reusable components
│   ├── __init__.py
│   ├── charts.py
│   └── forms.py
└── utils/               # Utility functions
    ├── __init__.py
    └── helpers.py

scripts/
├── __init__.py
└── data_processor.py    # Data processing scripts

tests/
├── __init__.py
└── test_app.py

config/
└── config.py            # Configuration management

data/
├── raw/                 # Raw input data
└── processed/           # Processed data
```

## Git Workflow

### Before Committing

1. Format code:
   ```bash
   black app/ scripts/ tests/
   ```

2. Run tests:
   ```bash
   pytest tests/ -v
   ```

3. Check quality:
   ```bash
   flake8 app/ scripts/ tests/
   ```

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

**Types:** feat, fix, docs, style, refactor, test, chore

**Example:**
```
feat: Add portfolio performance analysis

- Implement 52-week trading patterns
- Add dividend calculation logic
- Create visualization charts

Closes #123
```

## Debugging

### Enable Debug Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

### Using Python Debugger

```python
import pdb

def problematic_function():
    pdb.set_trace()  # Execution will pause here
    # Debug code...
```

## Common Issues

### Issue: Streamlit not reloading
**Solution:** Use `--logger.level=debug` and check for cache issues

### Issue: Slow data loading
**Solution:** Implement caching with `@st.cache_data`

### Issue: Module import errors
**Solution:** Ensure `__init__.py` exists in all packages

## Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [PEP 8 Style Guide](https://www.python.org/dev/peps/pep-0008/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [pytest Documentation](https://docs.pytest.org/)
