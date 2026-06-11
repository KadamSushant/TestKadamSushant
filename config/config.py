"""
Application Configuration Module

Manages application settings and configuration.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Paths
DATA_PATH = os.getenv("DATA_PATH", PROJECT_ROOT / "data")
LOG_PATH = os.getenv("LOG_PATH", PROJECT_ROOT / "logs")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", PROJECT_ROOT / "output")

# Application Settings
APP_ENV = os.getenv("APP_ENV", "development")
APP_DEBUG = os.getenv("APP_DEBUG", "True").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Streamlit Settings
STREAMLIT_LOGGER_LEVEL = os.getenv("STREAMLIT_LOGGER_LEVEL", "info")

# Pagination and Display
ITEMS_PER_PAGE = 20
MAX_UPLOAD_SIZE = 200  # MB

# API Configuration (if applicable)
API_TIMEOUT = 30  # seconds
API_RETRIES = 3


class Config:
    """Base configuration class."""
    
    ENV = APP_ENV
    DEBUG = APP_DEBUG
    LOG_LEVEL = LOG_LEVEL
    

class DevelopmentConfig(Config):
    """Development environment configuration."""
    
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production environment configuration."""
    
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing environment configuration."""
    
    DEBUG = True
    TESTING = True


# Configuration factory
def get_config():
    """Get configuration based on environment."""
    if APP_ENV == "production":
        return ProductionConfig()
    elif APP_ENV == "testing":
        return TestingConfig()
    else:
        return DevelopmentConfig()


# Export configuration instance
config = get_config()
