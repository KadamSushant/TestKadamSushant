# Setup and Installation Guide

## Prerequisites

- Python 3.8 or higher
- Git (optional, for version control)
- pip (Python package installer)

## Installation Steps

### 1. Clone or Download the Repository

```bash
# Using Git
git clone <repository-url>
cd "Python Streamlit - PortfolioManagement"

# Or extract the ZIP file and navigate to the directory
```

### 2. Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the `.env.example` file to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```
DEBUG=False
LOG_LEVEL=INFO
DATA_PATH=./data
```

### 5. Verify Installation

Run a quick test to verify everything is working:

```bash
python -m pytest tests/ -v
```

## Running the Application

### Development Mode

```bash
streamlit run app/main.py
```

The app will be available at `http://localhost:8501`

### Production Mode

```bash
streamlit run app/main.py --logger.level=error
```

## Troubleshooting

### Port Already in Use

If port 8501 is already in use:
```bash
streamlit run app/main.py --server.port=8502
```

### Virtual Environment Issues

Recreate the virtual environment:
```bash
deactivate
rm -rf venv  # On Windows: rmdir /s venv
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### Import Errors

Clear Python cache and reinstall:
```bash
pip cache purge
pip install --force-reinstall -r requirements.txt
```

## Next Steps

- Review [DEVELOPMENT.md](DEVELOPMENT.md) for development guidelines
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for project structure details
- See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for available functions
