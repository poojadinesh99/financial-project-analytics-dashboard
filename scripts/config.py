"""Configuration settings for the financial analytics dashboard."""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
SCRIPTS_DIR = BASE_DIR / "scripts"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# File paths
FINANCIALS_FILE = DATA_DIR / "financials.csv"
PROJECTS_FILE = DATA_DIR / "projects.csv"
PRODUCTS_FILE = DATA_DIR / "products.csv"

# Report paths
MONTHLY_REPORTS_DIR = REPORTS_DIR / "monthly"
MONTHLY_REPORTS_DIR.mkdir(exist_ok=True)

# ML model settings
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Date formats
DATE_FORMAT = "%Y-%m-%d"
MONTH_FORMAT = "%Y-%m"

# Report settings
PDF_FONT = "Helvetica"
CHART_DPI = 300
