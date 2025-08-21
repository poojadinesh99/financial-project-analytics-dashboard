"""Data cleaning, preprocessing, and integration module."""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any
import logging
from datetime import datetime

from config import DATE_FORMAT

logger = logging.getLogger(__name__)


class DataProcessor:
    """Handles data cleaning, preprocessing, and integration."""
    
    def __init__(self):
        """Initialize the DataProcessor."""
        pass
    
    def clean_financials(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess financial data.
        
        Args:
            df: Raw financials DataFrame
            
        Returns:
            Cleaned financials DataFrame
        """
        df = df.copy()
        
        # Handle missing values
        numeric_cols = ['Budget', 'Actual_Spend', 'Revenue']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].fillna(0)
        
        # Ensure Month is datetime
        df['Month'] = pd.to_datetime(df['Month'], format='%Y-%m')
        
        # Create calculated columns
        df['Budget_Variance'] = df['Actual_Spend'] - df['Budget']
        df['Budget_Variance_Percent'] = (df['Budget_Variance'] / df['Budget']) * 100
        df['Revenue_Margin'] = ((df['Revenue'] - df['Actual_Spend']) / df['Revenue']) * 100
        
        # Handle division by zero
        df['Budget_Variance_Percent'] = df['Budget_Variance_Percent'].replace([np.inf, -np.inf], 0)
        df['Revenue_Margin'] = df['Revenue_Margin'].replace([np.inf, -np.inf], 0)
        
        logger.info(f"Cleaned financials data: {len(df)} records")
        return df
    
    def clean_projects(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess projects data.
        
        Args:
            df: Raw projects DataFrame
            
        Returns:
            Cleaned projects DataFrame
        """
        df = df.copy()
        
        # Convert date columns
        date_cols = ['Start_Date', 'End_Date']
        for col in date_cols:
            df[col] = pd.to_datetime(df[col], format='%Y-%m-%d')
        
        # Calculate project duration in days
        df['Duration_Days'] = (df['End_Date'] - df['Start_Date']).dt.days
        
        # Create project status mapping
        status_mapping = {
            'Not Started': 0,
            'Planning': 1,
            'In Progress': 2,
            'Completed': 3
        }
        df['Status_Code'] = df['Status'].map(status_mapping).fillna(-1)
        
        logger.info(f"Cleaned projects data: {len(df)} records")
        return df
    
    def clean_products(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess products data.
        
        Args:
            df: Raw products DataFrame
            
        Returns:
            Cleaned products DataFrame
        """
        df = df.copy()
        
        # Ensure numeric columns
        numeric_cols = ['Units_Sold', 'Unit_Price', 'Cost_Per_Unit']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].fillna(0)
        
        # Create calculated columns
        df['Revenue_Per_Product'] = df['Units_Sold'] * df['Unit_Price']
        df['Cost_Per_Product'] = df['Units_Sold'] * df['Cost_Per_Unit']
        df['Profit_Per_Product'] = df['Revenue_Per_Product'] - df['Cost_Per_Product']
        df['Profit_Margin'] = (df['Profit_Per_Product'] / df['Revenue_Per_Product']) * 100
        
        # Handle division by zero
        df['Profit_Margin'] = df['Profit_Margin'].replace([np.inf, -np.inf], 0)
        
        logger.info(f"Cleaned products data: {len(df)} records")
        return df
    
    def integrate_data(self, financials: pd.DataFrame, projects: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
        """
        Integrate all three datasets.
        
        Args:
            financials: Cleaned financials DataFrame
            projects: Cleaned projects DataFrame
            products: Cleaned products DataFrame
            
        Returns:
            Integrated DataFrame
        """
        # Aggregate products data by project
        products_agg = products.groupby('Project').agg({
            'Units_Sold': 'sum',
            'Revenue_Per_Product': 'sum',
            'Cost_Per_Product': 'sum',
            'Profit_Per_Product': 'sum',
            'Profit_Margin': 'mean'
        }).reset_index()
        
        products_agg = products_agg.rename(columns={
            'Revenue_Per_Product': 'Total_Product_Revenue',
            'Cost_Per_Product': 'Total_Product_Cost',
            'Profit_Per_Product': 'Total_Product_Profit',
            'Profit_Margin': 'Avg_Product_Margin'
        })
        
        # Merge financials with projects
        integrated_df = financials.merge(
            projects[['Project', 'Project_Name', 'Start_Date', 'End_Date', 'Project_Manager', 'Status', 'Duration_Days']],
            on='Project',
            how='left'
        )
        
        # Merge with aggregated products data
        integrated_df = integrated_df.merge(
            products_agg,
            on='Project',
            how='left'
        )
        
        # Fill missing values
        integrated_df['Total_Product_Revenue'] = integrated_df['Total_Product_Revenue'].fillna(0)
        integrated_df['Total_Product_Cost'] = integrated_df['Total_Product_Cost'].fillna(0)
        integrated_df['Total_Product_Profit'] = integrated_df['Total_Product_Profit'].fillna(0)
        integrated_df['Avg_Product_Margin'] = integrated_df['Avg_Product_Margin'].fillna(0)
        
        # Create additional calculated columns
        integrated_df['Total_Revenue'] = integrated_df['Revenue'] + integrated_df['Total_Product_Revenue']
        integrated_df['Total_Cost'] = integrated_df['Actual_Spend'] + integrated_df['Total_Product_Cost']
        integrated_df['Overall_Profit'] = integrated_df['Total_Revenue'] - integrated_df['Total_Cost']
        integrated_df['Overall_Margin'] = (integrated_df['Overall_Profit'] / integrated_df['Total_Revenue']) * 100
        
        # Handle division by zero
        integrated_df['Overall_Margin'] = integrated_df['Overall_Margin'].replace([np.inf, -np.inf], 0)
        
        logger.info(f"Integrated data: {len(integrated_df)} records")
        return integrated_df
    
    def create_summary_tables(self, integrated_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Create summary tables for analysis.
        
        Args:
            integrated_df: Integrated DataFrame
            
        Returns:
            Dictionary of summary DataFrames
        """
        summaries = {}
        
        # Summary by Project
        project_summary = integrated_df.groupby('Project').agg({
            'Budget': 'sum',
            'Actual_Spend': 'sum',
            'Revenue': 'sum',
            'Budget_Variance': 'sum',
            'Revenue_Margin': 'mean',
            'Total_Product_Revenue': 'sum',
            'Overall_Profit': 'sum',
            'Overall_Margin': 'mean'
        }).reset_index()
        
        project_summary['Budget_Utilization'] = (project_summary['Actual_Spend'] / project_summary['Budget']) * 100
        summaries['project_summary'] = project_summary
        
        # Summary by Department
        dept_summary = integrated_df.groupby('Department').agg({
            'Budget': 'sum',
            'Actual_Spend': 'sum',
            'Revenue': 'sum',
            'Budget_Variance': 'sum',
            'Revenue_Margin': 'mean',
            'Overall_Profit': 'sum',
            'Overall_Margin': 'mean'
        }).reset_index()
        
        summaries['department_summary'] = dept_summary
        
        # Summary by Month
        monthly_summary = integrated_df.groupby('Month').agg({
            'Budget': 'sum',
            'Actual_Spend': 'sum',
            'Revenue': 'sum',
            'Budget_Variance': 'sum',
            'Revenue_Margin': 'mean',
            'Overall_Profit': 'sum',
            'Overall_Margin': 'mean'
        }).reset_index()
        
        monthly_summary['Month'] = pd.to_datetime(monthly_summary['Month'])
        monthly_summary = monthly_summary.sort_values('Month')
        summaries['monthly_summary'] = monthly_summary
        
        # KPI calculations
        kpis = {
            'total_budget': integrated_df['Budget'].sum(),
            'total_actual_spend': integrated_df['Actual_Spend'].sum(),
            'total_revenue': integrated_df['Revenue'].sum(),
            'total_variance': integrated_df['Budget_Variance'].sum(),
            'avg_revenue_margin': integrated_df['Revenue_Margin'].mean(),
            'total_profit': integrated_df['Overall_Profit'].sum(),
            'avg_overall_margin': integrated_df['Overall_Margin'].mean()
        }
        
        summaries['kpis'] = pd.DataFrame([kpis])
        
        logger.info("Created summary tables")
        return summaries


if __name__ == "__main__":
    from data_loader import DataLoader
    
    # Load and process data
    loader = DataLoader()
    loader.create_sample_data()
    
    financials, projects, products = loader.load_data()
    
    processor = DataProcessor()
    
    # Clean data
    clean_financials = processor.clean_financials(financials)
    clean_projects = processor.clean_projects(projects)
    clean_products = processor.clean_products(products)
    
    # Integrate data
    integrated_df = processor.integrate_data(clean_financials, clean_projects, clean_products)
    
    # Create summaries
    summaries = processor.create_summary_tables(integrated_df)
    
    print("Data processing completed successfully!")
    print(f"Integrated data shape: {integrated_df.shape}")
    print("\nAvailable summaries:")
    for key in summaries.keys():
        print(f"- {key}: {summaries[key].shape}")
