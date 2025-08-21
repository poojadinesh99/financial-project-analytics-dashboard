"""Data loading and initial preprocessing module."""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import Tuple, Optional

from config import FINANCIALS_FILE, PROJECTS_FILE, PRODUCTS_FILE

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Handles loading and initial preprocessing of financial data."""
    
    def __init__(self):
        """Initialize the DataLoader with file paths."""
        self.financials_path = FINANCIALS_FILE
        self.projects_path = PROJECTS_FILE
        self.products_path = PRODUCTS_FILE
        
    def load_data(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Load all three CSV files into DataFrames.
        
        Returns:
            Tuple of (financials_df, projects_df, products_df)
        """
        try:
            financials_df = pd.read_csv(self.financials_path)
            projects_df = pd.read_csv(self.projects_path)
            products_df = pd.read_csv(self.products_path)
            
            logger.info(f"Loaded {len(financials_df)} financial records")
            logger.info(f"Loaded {len(projects_df)} project records")
            logger.info(f"Loaded {len(products_df)} product records")
            
            return financials_df, projects_df, products_df
            
        except FileNotFoundError as e:
            logger.error(f"File not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def validate_data(self, df: pd.DataFrame, expected_columns: list) -> bool:
        """
        Validate DataFrame structure and required columns.
        
        Args:
            df: DataFrame to validate
            expected_columns: List of required column names
            
        Returns:
            True if validation passes
        """
        missing_cols = set(expected_columns) - set(df.columns)
        if missing_cols:
            logger.warning(f"Missing columns: {missing_cols}")
            return False
        return True
    
    def create_sample_data(self) -> None:
        """Create sample CSV files for testing purposes."""
        import os
        
        if not os.path.exists(self.financials_path):
            financials_data = {
                'Project': ['P001', 'P001', 'P002', 'P002', 'P003', 'P003', 'P004', 'P004', 'P005', 'P005'],
                'Month': ['2024-01', '2024-02', '2024-01', '2024-02', '2024-01', '2024-02', '2024-01', '2024-02', '2024-01', '2024-02'],
                'Budget': [100000, 100000, 150000, 150000, 200000, 200000, 120000, 120000, 180000, 180000],
                'Actual_Spend': [95000, 105000, 160000, 145000, 210000, 195000, 115000, 125000, 175000, 185000],
                'Revenue': [120000, 130000, 180000, 175000, 250000, 240000, 140000, 145000, 220000, 230000],
                'Department': ['Engineering', 'Engineering', 'Marketing', 'Marketing', 'Sales', 'Sales', 'IT', 'IT', 'Operations', 'Operations']
            }
            pd.DataFrame(financials_data).to_csv(self.financials_path, index=False)
            logger.info("Created sample financials.csv")
        
        if not os.path.exists(self.projects_path):
            projects_data = {
                'Project': ['P001', 'P002', 'P003', 'P004', 'P005'],
                'Project_Name': ['Website Redesign', 'Mobile App', 'CRM Integration', 'Data Migration', 'Cloud Migration'],
                'Start_Date': ['2024-01-01', '2024-01-15', '2024-02-01', '2024-02-15', '2024-03-01'],
                'End_Date': ['2024-06-30', '2024-08-31', '2024-07-31', '2024-09-30', '2024-12-31'],
                'Project_Manager': ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Wilson', 'Eve Brown'],
                'Status': ['In Progress', 'In Progress', 'Planning', 'Planning', 'Not Started']
            }
            pd.DataFrame(projects_data).to_csv(self.projects_path, index=False)
            logger.info("Created sample projects.csv")
        
        if not os.path.exists(self.products_path):
            products_data = {
                'Project': ['P001', 'P001', 'P002', 'P002', 'P003', 'P003', 'P004', 'P005'],
                'Product': ['Web Frontend', 'Web Backend', 'iOS App', 'Android App', 'CRM Module', 'API Gateway', 'Migration Tool', 'Cloud Service'],
                'Units_Sold': [1000, 1000, 500, 300, 200, 150, 100, 80],
                'Unit_Price': [50, 75, 100, 80, 200, 150, 300, 500],
                'Cost_Per_Unit': [30, 45, 60, 50, 120, 90, 180, 300]
            }
            pd.DataFrame(products_data).to_csv(self.products_path, index=False)
            logger.info("Created sample products.csv")


if __name__ == "__main__":
    loader = DataLoader()
    loader.create_sample_data()
    financials, projects, products = loader.load_data()
    print("Data loaded successfully!")
    print(f"Financials shape: {financials.shape}")
    print(f"Projects shape: {projects.shape}")
    print(f"Products shape: {products.shape}")
