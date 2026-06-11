# System Architecture

## Overview

This is a Streamlit-based Portfolio Management application designed to analyze and visualize investment portfolio performance, trading patterns, and financial metrics.

## Directory Structure

```
.
├── app/                          # Main application code
│   ├── __init__.py
│   ├── main.py                   # Application entry point
│   ├── pages/                    # Multi-page components
│   ├── components/               # Reusable Streamlit components
│   └── utils/                    # Utility functions
│
├── scripts/                      # Standalone scripts
│   ├── __init__.py
│   └── data_processor.py         # Data processing utilities
│
├── config/                       # Configuration management
│   └── config.py                 # Application configuration
│
├── data/                         # Data storage
│   ├── raw/                      # Raw input data (Excel files, CSVs)
│   └── processed/                # Cleaned and processed data
│
├── tests/                        # Test suite
│   ├── __init__.py
│   └── test_app.py               # Application tests
│
├── logs/                         # Application logs
│
├── requirements.txt              # Python dependencies
├── README.md                     # Project overview
├── SETUP.md                      # Installation guide
├── DEVELOPMENT.md                # Development guidelines
├── ARCHITECTURE.md               # This file
├── API_DOCUMENTATION.md          # API reference
├── CONTRIBUTING.md               # Contributing guidelines
└── .env.example                  # Environment variables template
```

## Core Modules

### 1. **app/main.py** (Application Entry Point)
- Configures Streamlit page settings
- Implements navigation and routing
- Manages sidebar controls
- Coordinates page rendering

**Key Functions:**
- `main()`: Main application loop
- `show_home()`: Home page content
- `show_analysis()`: Analysis page content
- `show_about()`: About page content

### 2. **scripts/data_processor.py** (Data Processing)
- Handles data cleaning and transformation
- Implements financial calculations
- Processes raw input data

**Key Functions:**
- `clean_portfolio_data()`: Data validation and cleaning
- `calculate_metrics()`: Financial metrics computation
- `aggregate_by_period()`: Time-based aggregation

### 3. **config/config.py** (Configuration)
- Centralizes application settings
- Manages environment variables
- Defines constants and thresholds

**Key Settings:**
- `DEBUG`: Debug mode flag
- `LOG_LEVEL`: Logging level
- `DATA_PATH`: Data directory path
- `THRESHOLDS`: Analysis thresholds

## Data Flow

```
┌─────────────────────┐
│   Raw Data Files    │
│  (Excel/CSV files)  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Data Processor     │
│  - Validation       │
│  - Cleaning         │
│  - Transformation   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Processed Data     │
│  (DataFrames)       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Streamlit Pages    │
│  - Analysis         │
│  - Visualization    │
│  - Reports          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Web Browser       │
│   (User Interface)  │
└─────────────────────┘
```

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | Streamlit | 1.28.1 |
| **Data Processing** | Pandas | 2.1.3 |
| **Numerical Computing** | NumPy | 1.26.2 |
| **Visualization** | Plotly, Matplotlib | 5.18.0, 3.8.2 |
| **Database** | SQLAlchemy | 2.0.23 |
| **Testing** | Pytest | 7.4.3 |
| **Code Quality** | Black, Flake8 | Latest |
| **Environment** | Python-dotenv | 1.0.0 |

## Component Interactions

```
┌──────────────────────────────┐
│    Streamlit Application     │
├──────────────────────────────┤
│  Pages & Components          │
│  ├─ Home Page               │
│  ├─ Analysis Page           │
│  ├─ About Page              │
│  └─ Sidebar Navigation      │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│    Data Processing Layer     │
│  ├─ Data Processor          │
│  ├─ Financial Calculators   │
│  └─ Report Generators       │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│    Configuration Layer       │
│  ├─ Environment Variables    │
│  ├─ Constants                │
│  └─ Settings                 │
└──────────┬───────────────────┘
           │
           ▼
┌──────────────────────────────┐
│    Data Storage Layer        │
│  ├─ Raw Data Files          │
│  ├─ Processed Data          │
│  └─ Cache                    │
└──────────────────────────────┘
```

## Caching Strategy

### Data Caching
```python
@st.cache_data
def load_portfolio_data(filepath: str) -> pd.DataFrame:
    # Cached: reuses until file changes
    return pd.read_csv(filepath)
```

### Resource Caching
```python
@st.cache_resource
def get_database_connection() -> Connection:
    # Cached: single instance for session
    return create_connection()
```

## Error Handling

### Error Hierarchy
- **ValidationError**: Data validation failures
- **ProcessingError**: Data processing failures
- **ConfigurationError**: Configuration issues
- **FileNotFoundError**: Missing files
- **ValueError**: Invalid values

### Error Handling Pattern
```python
try:
    result = process_data(input_data)
except ValidationError as e:
    st.error(f"Validation failed: {e}")
except ProcessingError as e:
    st.error(f"Processing error: {e}")
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    st.error("An unexpected error occurred")
```

## Performance Considerations

1. **Data Loading**: Cache large datasets
2. **Computations**: Pre-compute metrics when possible
3. **Visualizations**: Use Plotly for interactive charts
4. **Session State**: Leverage Streamlit's session state
5. **Lazy Loading**: Load data on demand

## Security Best Practices

1. **Environment Variables**: Store secrets in `.env`
2. **Input Validation**: Validate all user inputs
3. **Error Messages**: Don't expose internal details
4. **Dependencies**: Keep packages updated
5. **Logging**: Log security-relevant events

## Scalability

### Current Limitations
- Single-server deployment
- In-memory data processing
- Limited concurrent users

### Future Improvements
- Database backend for persistence
- Distributed data processing
- Multi-user session management
- API layer for external integrations

## Deployment

### Development
```bash
streamlit run app/main.py
```

### Production
```bash
streamlit run app/main.py \
  --server.port=8080 \
  --logger.level=error \
  --client.showErrorDetails=false
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app/main.py"]
```

## Testing Strategy

### Unit Tests
- Individual function testing
- Located in `tests/`
- Run with `pytest`

### Integration Tests
- Component interaction testing
- End-to-end workflows

### Performance Testing
- Data processing benchmarks
- Streamlit rendering optimization

## Logging

### Log Levels
- **DEBUG**: Detailed diagnostic information
- **INFO**: General informational messages
- **WARNING**: Warning messages
- **ERROR**: Error messages

### Log Configuration
```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

## Future Enhancements

1. **Multi-page App Structure**: Organize pages by feature
2. **Database Integration**: Persistent data storage
3. **API Layer**: RESTful API for external access
4. **Real-time Data**: Live market data integration
5. **Advanced Analytics**: ML-based predictions
6. **User Authentication**: Multi-user support
7. **Export Features**: PDF/Excel report generation
