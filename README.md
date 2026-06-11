# Python Streamlit Project

A minimal and efficient Streamlit-based application for building interactive data applications.

## Project Structure

```
.
├── app/                   # Main application code
│   ├── __init__.py
│   └── main.py           # Streamlit app entry point
├── data/                 # Data files and datasets
├── scripts/              # Utility and helper scripts
├── tests/                # Unit and integration tests
│   └── test_app.py
├── config/               # Configuration files
│   └── config.py
├── logs/                 # Application logs
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore rules
├── .env.example         # Environment variables template
└── README.md            # This file
```

## Installation

1. **Clone the repository** (if using Git):
```bash
git clone <repository-url>
cd "Python Streamlit"
```

2. **Create a virtual environment**:
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On macOS/Linux
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the Streamlit app:
```bash
streamlit run app/main.py
```

The app will be available at `http://localhost:8501`

## Running Tests

Execute tests using pytest:
```bash
pytest tests/
```

## Configuration

Set up your environment variables by copying `.env.example` to `.env` and updating the values as needed.

## Project Directories

- **app/**: Contains the main Streamlit application code
- **data/**: Store datasets, CSV files, and other data sources
- **scripts/**: Utility scripts for data processing, ETL, etc.
- **tests/**: Unit tests and integration tests
- **config/**: Configuration management
- **logs/**: Application logs directory

## Dependencies

See `requirements.txt` for a complete list of dependencies. Key packages:
- **streamlit**: Interactive web application framework
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computing
- **pytest**: Testing framework

## Contributing

1. Create a new branch for your feature
2. Make your changes
3. Add tests in `tests/`
4. Commit and push your branch

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or suggestions, please open an issue in the repository.
