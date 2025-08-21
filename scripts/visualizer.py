"""Data visualization module for financial analytics."""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import Dict, List, Optional

from config import REPORTS_DIR, CHART_DPI

# Set up plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Visualizer:
    """Handles creation of interactive and static visualizations."""
    
    def __init__(self):
        """Initialize the Visualizer."""
        self.reports_dir = REPORTS_DIR
        self.charts_dir = self.reports_dir / "charts"
        self.charts_dir.mkdir(exist_ok=True)
    
    def create_budget_vs_actual_plot(self, df: pd.DataFrame, save_path: Optional[str] = None) -> go.Figure:
        """
        Create budget vs actual spend visualization.
        
        Args:
            df: DataFrame with budget and actual spend data
            save_path: Optional path to save the plot
            
        Returns:
            Plotly figure object
        """
        fig = go.Figure()
        
        # Budget vs Actual by Project
        project_summary = df.groupby('Project').agg({
            'Budget': 'sum',
            'Actual_Spend': 'sum'
        }).reset_index()
        
        fig.add_trace(go.Bar(
            name='Budget',
            x=project_summary['Project'],
            y=project_summary['Budget'],
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Bar(
            name='Actual Spend',
            x=project_summary['Project'],
            y=project_summary['Actual_Spend'],
            marker_color='lightcoral'
        ))
        
        fig.update_layout(
            title='Budget vs Actual Spend by Project',
            xaxis_title='Project',
            yaxis_title='Amount ($)',
            barmode='group',
            height=500
        )
        
        if save_path:
            fig.write_html(str(save_path))
            logger.info(f"Saved budget vs actual plot to {save_path}")
        
        return fig
    
    def create_revenue_trends_plot(self, df: pd.DataFrame, save_path: Optional[str] = None) -> go.Figure:
        """
        Create revenue trends over time.
        
        Args:
            df: DataFrame with revenue data
            save_path: Optional path to save the plot
            
        Returns:
            Plotly figure object
        """
        monthly_data = df.groupby('Month').agg({
            'Revenue': 'sum',
            'Actual_Spend': 'sum'
        }).reset_index()
        
        monthly_data['Month'] = pd.to_datetime(monthly_data['Month'])
        monthly_data = monthly_data.sort_values('Month')
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=monthly_data['Month'],
            y=monthly_data['Revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='green', width=3)
        ))
        
        fig.add_trace(go.Scatter(
            x=monthly_data['Month'],
            y=monthly_data['Actual_Spend'],
            mode='lines+markers',
            name='Actual Spend',
            line=dict(color='red', width=3)
        ))
        
        fig.update_layout(
            title='Revenue and Spend Trends Over Time',
            xaxis_title='Month',
            yaxis_title='Amount ($)',
            height=500
        )
        
        if save_path:
            fig.write_html(str(save_path))
            logger.info(f"Saved revenue trends plot to {save_path}")
        
        return fig
    
    def create_profitability_chart(self, df: pd.DataFrame, save_path: Optional[str] = None) -> go.Figure:
        """
        Create product profitability visualization.
        
        Args:
            df: DataFrame with product data
            save_path: Optional path to save the plot
            
        Returns:
            Plotly figure object
        """
        # Calculate profitability metrics
        profitability = df.groupby('Project').agg({
            'Overall_Profit': 'sum',
            'Overall_Margin': 'mean',
            'Total_Product_Revenue': 'sum'
        }).reset_index()
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Profit by Project', 'Margin by Project', 
                          'Revenue by Project', 'Profit vs Margin'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # Profit by Project
        fig.add_trace(
            go.Bar(x=profitability['Project'], y=profitability['Overall_Profit'],
                   name='Profit', marker_color='blue'),
            row=1, col=1
        )
        
        # Margin by Project
        fig.add_trace(
            go.Bar(x=profitability['Project'], y=profitability['Overall_Margin'],
                   name='Margin %', marker_color='orange'),
            row=1, col=2
        )
        
        # Revenue by Project
        fig.add_trace(
            go.Bar(x=profitability['Project'], y=profitability['Total_Product_Revenue'],
                   name='Revenue', marker_color='green'),
            row=2, col=1
        )
        
        # Profit vs Margin scatter
        fig.add_trace(
            go.Scatter(x=profitability['Overall_Margin'], y=profitability['Overall_Profit'],
                       mode='markers+text', text=profitability['Project'],
                       textposition="top center", name='Projects'),
            row=2, col=2
        )
        
        fig.update_layout(
            title='Project Profitability Analysis',
            height=800,
            showlegend=False
        )
        
        if save_path:
            fig.write_html(str(save_path))
            logger.info(f"Saved profitability chart to {save_path}")
        
        return fig
    
    def create_department_analysis(self, df: pd.DataFrame, save_path: Optional[str] = None) -> go.Figure:
        """
        Create department-wise analysis visualization.
        
        Args:
            df: DataFrame with department data
            save_path: Optional path to save the plot
            
        Returns:
            Plotly figure object
        """
        dept_summary = df.groupby('Department').agg({
            'Budget': 'sum',
            'Actual_Spend': 'sum',
            'Revenue': 'sum',
            'Budget_Variance': 'sum'
        }).reset_index()
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Budget vs Actual by Department', 'Revenue by Department',
                          'Budget Variance by Department', 'Department Performance'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "table"}]]
        )
        
        # Budget vs Actual
        fig.add_trace(
            go.Bar(name='Budget', x=dept_summary['Department'], y=dept_summary['Budget'],
                   marker_color='lightblue'),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(name='Actual', x=dept_summary['Department'], y=dept_summary['Actual_Spend'],
                   marker_color='lightcoral'),
            row=1, col=1
        )
        
        # Revenue by Department
        fig.add_trace(
            go.Bar(x=dept_summary['Department'], y=dept_summary['Revenue'],
                   marker_color='green'),
            row=1, col=2
        )
        
        # Budget Variance
        colors = ['red' if x < 0 else 'green' for x in dept_summary['Budget_Variance']]
        fig.add_trace(
            go.Bar(x=dept_summary['Department'], y=dept_summary['Budget_Variance'],
                   marker_color=colors),
            row=2, col=1
        )
        
        # Performance table
        dept_summary['Utilization'] = (dept_summary['Actual_Spend'] / dept_summary['Budget'] * 100).round(2)
        dept_summary['Profit'] = dept_summary['Revenue'] - dept_summary['Actual_Spend']
        
        fig.add_trace(
            go.Table(
                header=dict(values=['Department', 'Budget', 'Actual', 'Revenue', 'Variance', 'Utilization %', 'Profit']),
                cells=dict(values=[
                    dept_summary['Department'],
                    dept_summary['Budget'].round(0),
                    dept_summary['Actual_Spend'].round(0),
                    dept_summary['Revenue'].round(0),
                    dept_summary['Budget_Variance'].round(0),
                    dept_summary['Utilization'],
                    dept_summary['Profit'].round(0)
                ])
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title='Department-wise Financial Analysis',
            height=800,
            showlegend=False
        )
        
        if save_path:
            fig.write_html(str(save_path))
            logger.info(f"Saved department analysis to {save_path}")
        
        return fig
    
    def create_kpi_dashboard(self, summaries: Dict[str, pd.DataFrame], save_path: Optional[str] = None) -> go.Figure:
        """
        Create KPI dashboard visualization.
        
        Args:
            summaries: Dictionary of summary DataFrames
            save_path: Optional path to save the plot
            
        Returns:
            Plotly figure object
        """
