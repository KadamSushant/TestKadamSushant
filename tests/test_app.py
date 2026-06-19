"""
Unit Tests for the Streamlit Application

Run with: pytest tests/test_app.py
"""

import sys
from pathlib import Path

import pytest

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import main as app_module  # noqa: E402


class TestAppStructure:
    """Test the basic structure of the application."""

    def test_main_module_exists(self):
        """Test that main module is accessible."""
        assert app_module is not None

    def test_import_required_modules(self):
        """Test that required modules can be imported."""
        try:
            import numpy  # noqa: F401
            import pandas  # noqa: F401
            import streamlit  # noqa: F401

            assert True
        except ImportError:
            assert False, "Required modules not installed"


class TestDataProcessing:
    """Test data processing functions."""

    def test_sample_data_generation(self):
        """Test sample data generation."""
        import numpy as np
        import pandas as pd

        data = pd.DataFrame(
            {
                "Date": pd.date_range("2024-01-01", periods=10),
                "Value": np.random.randint(100, 500, 10),
                "Category": np.random.choice(["A", "B", "C"], 10),
            }
        )

        assert len(data) == 10
        assert list(data.columns) == ["Date", "Value", "Category"]
        assert all(data["Value"] >= 100) and all(data["Value"] <= 500)


class TestConfiguration:
    """Test configuration management."""

    def test_config_import(self):
        """Test that config module can be imported."""
        try:
            from config import config

            assert config is not None
        except ImportError:
            assert False, "Config module not accessible"


@pytest.fixture
def sample_dataframe():
    """Fixture providing a sample DataFrame."""
    import pandas as pd

    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "value": [10, 20, 30, 40, 50],
            "category": ["A", "B", "A", "C", "B"],
        }
    )


def test_dataframe_shape(sample_dataframe):
    """Test sample dataframe dimensions."""
    assert sample_dataframe.shape == (5, 3)


def test_dataframe_columns(sample_dataframe):
    """Test sample dataframe columns."""
    expected_columns = ["id", "value", "category"]
    assert list(sample_dataframe.columns) == expected_columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
