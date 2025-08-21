"""Automated report generation module."""

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime
import logging
from pathlib import Path
import xlsxwriter
from typing import Dict, Optional

from config import MONTHLY_REPORTS_DIR, PDF_FONT
from visualizer import Visualizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Handles automated generation of PDF and Excel reports."""
    
    def __init__(self):
        """Initialize the ReportGenerator."""
        self.reports_dir = MONTHLY_REPORTS_DIR
        self.visualizer = Visualizer()
        
    def generate_pdf_report(self, data: Dict[str, pd.DataFrame], report_type: str = "monthly") -> str:
        """
        Generate comprehensive PDF report.
        
        Args:
            data: Dictionary containing all data and summaries
            report_type: Type of report (monthly, quarterly, etc.)
            
        Returns:
            Path to generated PDF file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_type}_report_{timestamp}.pdf"
        filepath = self.reports_dir / filename
        
        with PdfPages(filepath) as pdf:
            # Title page
            fig = plt.figure(figsize=(8.5, 11))
            fig.text(0.5, 0.7, f"{report_type.title()} Financial Report", 
                    ha='center', va='center', fontsize=20, fontweight='bold')
            fig.text(0.5, 0.6, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                    ha='center', va='center', fontsize=12)
            pdf.savefig(fig, bbox_inches='tight')
            plt.close()
            
            # Executive Summary
            self._create_executive_summary_page(pdf, data)
            
            # Financial Overview
            self._create_financial_overview_page(pdf, data)
            
            # Project Analysis
            self._create_project_analysis_page(pdf, data)
            
            # Department Analysis
            self._create_department_analysis_page(pdf, data)
            
            # KPI Dashboard
            self._create_kpi_dashboard_page(pdf, data)
            
            logger.info(f"PDF report generated: {filepath}")
            return str(filepath)
    
    def generate_excel_report(self, data: Dict[str, pd.DataFrame], report_type: str = "monthly") -> str:
        """
        Generate comprehensive Excel report.
        
        Args:
            data: Dictionary containing all data and summaries
            report_type: Type of report (monthly, quarterly, etc.)
            
        Returns:
            Path to generated Excel file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_type}_report_{timestamp}.xlsx"
        filepath = self.reports_dir / filename
        
        with xlsxwriter.Workbook(filepath) as workbook:
            # Define formats
            header_format = workbook.add_format({
                'bold': True,
                'font_color': 'white',
                'bg_color': '#4472C4',
                'border': 1
            })
            
            money_format = workbook.add_format({'num_format': '$#,##0'})
            percent_format = workbook.add_format({'num_format': '0.00%'})
            
            # Executive Summary
            self._create_excel_executive_summary(workbook, data, header_format, money_format, percent_format)
            
            # Detailed Data
            self._create_excel_detailed_data(workbook, data, header_format, money_format, percent_format)
            
            # Charts
            self._create_excel_charts(workbook, data)
            
            logger.info(f"Excel report generated: {filepath}")
            return str(filepath)
    
    def _create_executive_summary_page(self, pdf: PdfPages, data: Dict[str, pd.DataFrame]):
        """Create executive summary page."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('Executive Summary', fontsize=16, fontweight='bold')
        
        # KPI Summary
        kpis = data['kpis'].iloc[0]
        summary_text = f"""
        Total Budget: ${kpis['total_budget']:,.0f}
        Total Actual Spend: ${kpis['total_actual_spend']:,.0f}
        Total Revenue: ${kpis['total_revenue']:,.0f}
        Total Variance: ${kpis['total_variance']:,.0f}
        Average Revenue Margin: {kpis['avg_revenue_margin']:.1f}%
        Total Profit: ${kpis['total_profit']:,.0f}
        Average Overall Margin: {kpis['avg_overall_margin']:.1f}%
        """
        
        ax1.text(0.1, 0.5, summary_text, transform=ax1.transAxes, 
                fontsize=10, verticalalignment='center')
        ax1.set_title('Key Performance Indicators')
        ax1.axis('off')
        
        # Budget vs Actual
        project_summary = data['project_summary']
        ax2.bar(project_summary['Project'], project_summary['Budget'], 
                label='Budget', alpha=0.7)
        ax2.bar(project_summary['Project'], project_summary['Actual_Spend'], 
                label='Actual', alpha=0.7)
        ax2.set_title('Budget vs Actual by Project')
        ax2.legend()
        ax2.tick_params(axis='x', rotation=45)
        
        # Revenue Trends
        monthly_summary = data['monthly_summary']
        ax3.plot(monthly_summary['Month'], monthly_summary['Revenue'], 
                marker='o', label='Revenue')
        ax3.plot(monthly_summary['Month'], monthly_summary['Actual_Spend'], 
                marker='s', label='Actual Spend')
        ax3.set_title('Revenue Trends')
        ax3.legend()
        ax3.tick_params(axis='x', rotation=45)
        
        # Department Performance
        dept_summary = data['department_summary']
        ax4.bar(dept_summary['Department'], dept_summary['Overall_Profit'])
        ax4.set_title('Profit by Department')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_financial_overview_page(self, pdf: PdfPages, data: Dict[str, pd.DataFrame]):
        """Create financial overview page."""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('Financial Overview', fontsize=16, fontweight='bold')
        
        # Revenue vs Spend scatter
        project_summary = data['project_summary']
        axes[0, 0].scatter(project_summary['Actual_Spend'], project_summary['Revenue'])
        axes[0, 0].set_xlabel('Actual Spend')
        axes[0, 0].set_ylabel('Revenue')
        axes[0, 0].set_title('Revenue vs Spend by Project')
        
        # Budget utilization histogram
        project_summary['Utilization'] = (project_summary['Actual_Spend'] / project_summary['Budget']) * 100
        axes[0, 1].hist(project_summary['Utilization'], bins=10, edgecolor='black')
        axes[0, 1].set_xlabel('Budget Utilization %')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].set_title('Budget Utilization Distribution')
        
        # Revenue margin boxplot
        axes[1, 0].boxplot([data['project_summary']['Revenue_Margin'], 
                           data['department_summary']['Revenue_Margin']])
        axes[1, 0].set_xticklabels(['Projects', 'Departments'])
        axes[1, 0].set_ylabel('Revenue Margin %')
        axes[1, 0].set_title('Revenue Margin Distribution')
        
        # Monthly trends
        monthly_summary = data['monthly_summary']
        axes[1, 1].plot(monthly_summary['Month'], monthly_summary['Overall_Margin'], 
                       marker='o')
        axes[1, 1].set_title('Monthly Margin Trends')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_project_analysis_page(self, pdf: PdfPages, data: Dict[str, pd.DataFrame]):
        """Create project analysis page."""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('Project Analysis', fontsize=16, fontweight='bold')
        
        project_summary = data['project_summary']
        
        # Budget vs Actual
        axes[0, 0].bar(project_summary['Project'], project_summary['Budget'], 
                      label='Budget', alpha=0.7)
        axes[0, 0].bar(project_summary['Project'], project_summary['Actual_Spend'], 
                      label='Actual', alpha=0.7)
        axes[0, 0].set_title('Budget vs Actual by Project')
        axes[0, 0].legend()
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Profit by Project
        axes[0, 1].bar(project_summary['Project'], project_summary['Overall_Profit'])
        axes[0, 1].set_title('Profit by Project')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Revenue Margin
        axes[1, 0].bar(project_summary['Project'], project_summary['Revenue_Margin'])
        axes[1, 0].set_title('Revenue Margin by Project')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Budget Variance
        axes[1, 1].bar(project_summary['Project'], project_summary['Budget_Variance'])
        axes[1, 1].set_title('Budget Variance by Project')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_department_analysis_page(self, pdf: PdfPages, data: Dict[str, pd.DataFrame]):
        """Create department analysis page."""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('Department Analysis', fontsize=16, fontweight='bold')
        
        dept_summary = data['department_summary']
        
        # Budget vs Actual
        axes[0, 0].bar(dept_summary['Department'], dept_summary['Budget'], 
                      label='Budget', alpha=0.7)
        axes[0, 0].bar(dept_summary['Department'], dept_summary['Actual_Spend'], 
                      label='Actual', alpha=0.7)
        axes[0, 0].set_title('Budget vs Actual by Department')
        axes[0, 0].legend()
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Profit by Department
        axes[0, 1].bar(dept_summary['Department'], dept_summary['Overall_Profit'])
        axes[0, 1].set_title('Profit by Department')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Revenue by Department
        axes[1, 0].bar(dept_summary['Department'], dept_summary['Revenue'])
        axes[1, 0].set_title('Revenue by Department')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Budget Variance
        colors = ['red' if x < 0 else 'green' for x in dept_summary['Budget_Variance']]
        axes[1, 1].bar(dept_summary['Department'], dept_summary['Budget_Variance'], color=colors)
        axes[1, 1].set_title('Budget Variance by Department')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_kpi_dashboard_page(self, pdf: PdfPages, data: Dict[str, pd.DataFrame]):
        """Create KPI dashboard page."""
        fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
        fig.suptitle('KPI Dashboard', fontsize=16, fontweight='bold')
        
        # Overall metrics
        kpis = data['kpis'].iloc[0]
        
        # Create a summary table
        summary_data = [
            ['Metric', 'Value'],
            ['Total Budget', f"${kpis['total_budget']:,.0f}"],
            ['Total Actual', f"${kpis['total_actual_spend']:,.0f}"],
            ['Total Revenue', f"${kpis['total_revenue']:,.0f}"],
            ['Total Profit', f"${kpis['total_profit']:,.0f}"],
            ['Avg Revenue Margin', f"{kpis['avg_revenue_margin']:.1f}%"],
            ['Avg Overall Margin', f"{kpis['avg_overall_margin']:.1f}%"]
        ]
        
        table = axes[0, 0].table(cellText=summary_data, loc='center', cellLoc='left')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1.2, 1.5)
        axes[0, 0].set_title('Key Metrics Summary')
        axes[0, 0].axis('off')
        
        # Project performance ranking
        project_summary = data['project_summary'].nlargest(5, 'Overall_Profit')
        axes[0, 1].barh(project_summary['Project'], project_summary['Overall_Profit'])
        axes[0, 1].set_title('Top 5 Projects by Profit')
        
        # Department performance
        dept_summary = data['department_summary']
        axes[1, 0].pie(dept_summary['Overall_Profit'], labels=dept_summary['Department'], autopct='%1.1f%%')
        axes[1, 0].set_title('Profit Distribution by Department')
        
        # Monthly trend
        monthly_summary = data['monthly_summary']
        axes[1, 1].plot(monthly_summary['Month'], monthly_summary['Overall_Margin'], marker='o')
        axes[1, 1].set_title('Monthly Margin Trend')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_excel_executive_summary(self, workbook, data: Dict[str, pd.DataFrame], 
                                      header_format, money_format, percent_format):
        """Create executive summary in Excel."""
        worksheet = workbook.add_worksheet('Executive Summary')
        
        # Write KPIs
        kpis = data['kpis'].iloc[0]
        kpi_data = [
            ['Metric', 'Value'],
            ['Total Budget', kpis['total_budget']],
            ['Total Actual Spend', kpis['total_actual_spend']],
            ['Total Revenue', kpis['total_revenue']],
            ['Total Variance', kpis['total_variance']],
            ['Average Revenue Margin', kpis['avg_revenue_margin'] / 100],
            ['Total Profit', kpis['total_profit']],
            ['Average Overall Margin', kpis['avg_overall_margin'] / 100]
        ]
        
        for row, (metric, value) in enumerate(kpi_data):
            worksheet.write(row, 0, metric, header_format if row == 0 else None)
            if isinstance(value, (int, float)):
                if 'Margin' in metric:
                    worksheet.write(row, 1, value, percent_format)
                else:
                    worksheet.write(row, 1, value, money_format)
            else:
                worksheet.write(row, 1, value)
    
    def _create_excel_detailed_data(self, workbook, data: Dict[str, pd.DataFrame], 
                                  header_format, money_format, percent_format):
        """Create detailed data in Excel."""
        for sheet_name, df in data.items():
            worksheet = workbook.add_worksheet(sheet_name)
            worksheet.write_row(0, 0, df.columns.tolist(), header_format)
            for i, row in enumerate(df.values):
                worksheet.write_row(i + 1, 0, row)
    
    def _create_excel_charts(self, workbook, data: Dict[str, pd.DataFrame]):
        """Create charts in Excel."""
        for sheet_name, df in data.items():
            worksheet = workbook.add_worksheet(f"{sheet_name}_Charts")
            
            # Create charts
            chart = workbook.add_chart({'type': 'column'})
            chart.add_series({
                'values': f"{sheet_name}!B2:B{len(df) + 1}",
                'categories': f"{sheet_name}!A2:A{len(df) + 1}",
                'name': 'Data'
            })
            worksheet.insert_chart('D2', chart)


if __name__ == "__main__":
    from data_loader import DataLoader
    from data_processor import DataProcessor
    
    # Load and process data
    loader = DataLoader()
    loader.create_sample_data()
    
    financials, projects, products = loader.load_data()
    
    processor = DataProcessor()
    
    # Clean and integrate data
    clean_financials = processor.clean_financials(financials)
    clean_projects = processor.clean_projects(projects)
    clean_products = processor.clean_products(products)
    
    integrated_df = processor.integrate_data(clean_financials, clean_projects, clean_products)
    summaries = processor.create_summary_tables(integrated_df)
    
    # Generate reports
    generator = ReportGenerator()
    pdf_path = generator.generate_pdf_report(summaries)
    excel_path = generator.generate_excel_report(summaries)
    
    print("Reports generated successfully!")
    print(f"PDF Report: {pdf_path}")
    print(f"Excel Report: {excel_path}")
