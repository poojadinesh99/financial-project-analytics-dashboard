# Financial Project Analytics Dashboard

A comprehensive analytics dashboard for financial project analysis and visualization.

## Project Structure

```
├── data/                    # Data storage directory
│   ├── financials.csv       # Financial data
│   ├── projects.csv         # Project information
│   └── products.csv         # Product data
├── scripts/                 # Python scripts for ETL, visualization, ML
│   ├── __init__.py
│   ├── config.py           # Configuration settings
│   ├── data_loader.py      # Data loading and preprocessing
│   ├── data_processor.py   # Data cleaning and integration
│   ├── visualizer.py       # Visualization functions
│   ├── ml_model.py         # Machine learning model
│   ├── report_generator.py # Report generation
│   ├── main.py            # Main execution script
│   └── run_analysis.py    # Quick run script
├── notebooks/              # Jupyter notebooks
│   └── financial_analysis.ipynb
├── reports/               # Generated reports
│   └── monthly/          # Monthly reports
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
└── .gitignore           # Git ignore rules
```

## Features

### 1. Data Loading and Cleaning
- Loads three CSV files: financials.csv, projects.csv, products.csv
- Handles missing values and data type corrections
- Creates calculated columns for analysis

### 2. Data Integration
- Joins financials with projects on Project column
- Joins resulting table with products on Project column
- Creates comprehensive integrated dataset

### 3. Analytics and KPIs
- **Summary Tables**: total budget, actual spend, revenue by project, department, month
- **KPIs**: budget variance, revenue margin, units sold per project/product
- **Calculated Metrics**: profit margins, utilization rates, variance percentages

### 4. Machine Learning
- **Model**: Random Forest Regressor for budget deviation prediction
- **Features**: budget, revenue, department, duration, product metrics
- **Metrics**: RMSE, R² score, feature importance analysis

### 5. Visualizations
- Interactive plots using Plotly
- Budget vs Actual spend by project
- Revenue trends over time
- Product profitability charts
- Department performance analysis

### 6. Automated Reporting
- **PDF Reports**: Comprehensive monthly reports with charts and analysis
- **Excel Reports**: Detailed spreadsheets with multiple sheets
- **Automated Generation**: Monthly reports for Finance and Project teams

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Complete Analysis
```bash
python scripts/main.py
```

### 3. Run Individual Components
```bash
# Load and process data
python scripts/data_loader.py

# Train ML model
python scripts/ml_model.py

# Generate reports
python scripts/report_generator.py
```

### 4. Use Jupyter Notebook
```bash
jupyter notebook notebooks/financial_analysis.ipynb
```

## Usage Examples

### Basic Analysis
```python
from scripts.main import FinancialAnalyticsDashboard

dashboard = FinancialAnalyticsDashboard()
results = dashboard.run_complete_analysis()
```

### Custom Data Processing
```python
from scripts.data_processor import DataProcessor

processor = DataProcessor()
clean_data = processor.clean_financials(raw_data)
summaries = processor.create_summary_tables(integrated_data)
```

### ML Model Training
```python
from scripts.ml_model import BudgetDeviationModel

model = BudgetDeviationModel()
X, y = model.prepare_features(data)
metrics = model.train_model(X, y)
```

## Data Schema

### financials.csv
- Project: Project identifier
- Month: Reporting month (YYYY-MM)
- Budget: Allocated budget
- Actual_Spend: Actual expenditure
- Revenue: Generated revenue
- Department: Department name

### projects.csv
- Project: Project identifier
- Project_Name: Project name
- Start_Date: Project start date
- End_Date: Project end date
- Project_Manager: Project manager name
- Status: Project status

### products.csv
- Project: Project identifier
- Product: Product name
- Units_Sold: Number of units sold
- Unit_Price: Price per unit
- Cost_Per_Unit: Cost per unit

## Output Files

### Reports Directory
- **PDF Reports**: `reports/monthly/monthly_report_YYYYMMDD_HHMMSS.pdf`
- **Excel Reports**: `reports/monthly/monthly_report_YYYYMMDD_HHMMSS.xlsx`
- **ML Model**: `budget_deviation_model.pkl`

### Charts
- Budget vs Actual spend by project
- Revenue trends over time
- Product profitability analysis
- Department performance metrics

## Configuration

All configuration settings are in `scripts/config.py`:
- File paths and directories
- ML model parameters
- Report settings
- Date formats

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.
