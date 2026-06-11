# Contributing Guidelines

## Welcome!

Thank you for your interest in contributing to the Portfolio Management project! This document provides guidelines for contributing.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Report issues professionally

## Getting Started

### 1. Fork and Clone

```bash
git clone https://github.com/yourusername/portfolio-management.git
cd portfolio-management
```

### 2. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

Branch naming conventions:
- `feature/` - New features
- `bugfix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions

### 3. Set Up Development Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
```

## Making Changes

### Before You Start

1. Check [issues](https://github.com/yourrepo/issues) for existing work
2. Create a new issue for your feature/bug
3. Get approval for major changes

### Code Quality Standards

#### Style Guide
```bash
# Format code
black app/ scripts/ tests/

# Check style
flake8 app/ scripts/ tests/

# Lint code
pylint app/ scripts/
```

#### Documentation
- Add docstrings to all functions
- Update README if adding features
- Comment complex logic

#### Testing
- Write unit tests for new code
- Run all tests before submitting
- Aim for >80% code coverage

```bash
# Run tests with coverage
pytest --cov=app tests/ -v
```

### Example: Contributing a New Feature

**Feature**: Add portfolio performance benchmark comparison

```python
# File: scripts/benchmark.py
"""Portfolio benchmark comparison utilities."""

import pandas as pd
from typing import Tuple


def calculate_benchmark_returns(
    portfolio_returns: pd.Series,
    benchmark_returns: pd.Series,
    period: str = 'monthly'
) -> Tuple[float, float]:
    """
    Compare portfolio returns against benchmark.
    
    Args:
        portfolio_returns: Portfolio return series
        benchmark_returns: Benchmark return series
        period: Period for comparison ('daily', 'monthly', 'yearly')
        
    Returns:
        Tuple of (portfolio_return, benchmark_return)
        
    Raises:
        ValueError: If series length mismatch
    """
    if len(portfolio_returns) != len(benchmark_returns):
        raise ValueError("Series lengths must match")
    
    # Implementation...
    return (portfolio_ret, benchmark_ret)


def calculate_alpha(
    portfolio_return: float,
    risk_free_rate: float,
    beta: float,
    market_return: float
) -> float:
    """
    Calculate Jensen's Alpha.
    
    Args:
        portfolio_return: Portfolio return percentage
        risk_free_rate: Risk-free rate percentage
        beta: Portfolio beta
        market_return: Market return percentage
        
    Returns:
        Alpha value
    """
    return portfolio_return - (risk_free_rate + beta * (market_return - risk_free_rate))
```

**Tests**: Create `tests/test_benchmark.py`

```python
import pytest
import pandas as pd
from scripts.benchmark import calculate_benchmark_returns, calculate_alpha


def test_calculate_benchmark_returns():
    """Test benchmark comparison calculation."""
    portfolio = pd.Series([0.05, 0.03, 0.02, -0.01])
    benchmark = pd.Series([0.03, 0.02, 0.01, 0.00])
    
    p_ret, b_ret = calculate_benchmark_returns(portfolio, benchmark)
    
    assert p_ret > b_ret
    assert isinstance(p_ret, (float, int))


def test_calculate_benchmark_returns_mismatch():
    """Test error handling for mismatched series."""
    portfolio = pd.Series([0.05, 0.03])
    benchmark = pd.Series([0.03, 0.02, 0.01])
    
    with pytest.raises(ValueError):
        calculate_benchmark_returns(portfolio, benchmark)


def test_calculate_alpha():
    """Test Jensen's Alpha calculation."""
    alpha = calculate_alpha(
        portfolio_return=0.12,
        risk_free_rate=0.03,
        beta=1.2,
        market_return=0.08
    )
    
    # Alpha = 0.12 - (0.03 + 1.2 * (0.08 - 0.03)) = -0.03
    assert abs(alpha - (-0.03)) < 0.001
```

## Submitting Changes

### 1. Commit Your Changes

```bash
git add .
git commit -m "feat: add benchmark comparison functionality

- Implement benchmark comparison metrics
- Add Jensen's Alpha calculation
- Create comprehensive tests with 95% coverage

Closes #42"
```

Commit message format:
```
<type>: <subject>

<body>

<footer>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `style:` Formatting
- `refactor:` Code restructuring
- `test:` Test additions
- `chore:` Build/tool updates

### 2. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 3. Create a Pull Request

- Use descriptive title: "Add benchmark comparison metrics"
- Reference related issues: "Closes #42"
- Describe changes and testing approach
- Include any breaking changes

#### PR Template

```markdown
## Description
Brief description of changes.

## Changes
- Bullet point 1
- Bullet point 2

## Testing
Describe how you tested this.

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Updated documentation
- [ ] New tests added with >80% coverage
- [ ] All tests pass
- [ ] No new warnings

## Related Issues
Closes #42
```

## Code Review Process

1. **Automated Checks**
   - Code quality analysis
   - Test coverage
   - Lint checks

2. **Manual Review**
   - Code correctness
   - Architecture alignment
   - Performance implications

3. **Approval & Merge**
   - At least 1 approval required
   - All checks must pass
   - Squash and merge preferred

## Common Contribution Areas

### Easy (Good for First-Time Contributors)
- [ ] Documentation improvements
- [ ] Adding tests
- [ ] Code formatting fixes
- [ ] README updates
- [ ] Comment clarifications

### Medium
- [ ] Bug fixes
- [ ] Small feature additions
- [ ] Refactoring existing code
- [ ] Performance improvements

### Hard (Discuss with Maintainers First)
- [ ] Architecture changes
- [ ] Major features
- [ ] Breaking changes
- [ ] New dependencies

## Testing Checklist

Before submitting a PR:

```bash
# 1. Run all tests
pytest tests/ -v

# 2. Check coverage
pytest --cov=app tests/ --cov-report=html

# 3. Format code
black app/ scripts/ tests/

# 4. Check style
flake8 app/ scripts/ tests/

# 5. Lint
pylint app/ scripts/

# 6. Run locally
streamlit run app/main.py
```

## Documentation

### Docstring Format

```python
def function_name(param1: str, param2: int) -> dict:
    """
    Brief description.
    
    Detailed description if needed.
    
    Args:
        param1 (str): Description
        param2 (int): Description
        
    Returns:
        dict: Description of return value
        
    Raises:
        ValueError: When condition
        TypeError: When condition
        
    Examples:
        >>> result = function_name("test", 42)
        >>> print(result)
    """
```

### Type Hints

Always include type hints:
```python
from typing import Optional, List, Dict, Tuple

def process_data(
    filepath: str,
    columns: Optional[List[str]] = None
) -> Dict[str, float]:
    """Process data and return metrics."""
```

## Reporting Issues

### Issue Template

```markdown
## Description
Clear description of the issue.

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen.

## Actual Behavior
What actually happens.

## Environment
- OS: Windows/macOS/Linux
- Python: 3.9/3.10/3.11
- Streamlit: 1.28.1

## Logs/Error Messages
```
Paste relevant error messages
```

## Suggestions
Any ideas for solutions.
```

## Questions or Need Help?

- 📖 Check [SETUP.md](SETUP.md)
- 📚 Read [DEVELOPMENT.md](DEVELOPMENT.md)
- 🏗️ See [ARCHITECTURE.md](ARCHITECTURE.md)
- 📋 Review [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- 💬 Open a Discussion
- 🐛 File an Issue

## Recognition

Contributors will be:
- Added to CONTRIBUTORS.md
- Mentioned in release notes
- Appreciated for their work!

## License

By contributing, you agree that your contributions will be licensed under the project's license.

---

**Thank you for contributing!** 🎉
