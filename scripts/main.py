"""Main execution script for the financial analytics dashboard."""

import sys
import logging
from pathlib import Path

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent))

from data_loader import DataLoader
from data_processor import DataProcessor
from visualizer import Visualizer
from ml_model import BudgetDeviationModel
from report_generator import ReportGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FinancialAnalyticsDashboard:
    """Main class for running the financial analytics dashboard."""
    
    def __init__(self):
        """Initialize the dashboard."""
        self.loader = DataLoader()
        self.processor = DataProcessor()
        self.visualizer = Visualizer()
        self.ml_model = BudgetDeviationModel()
        self.report_generator = ReportGenerator()
        
    def run_complete_analysis(self):
        """Run the complete analysis pipeline."""
        logger.info("Starting complete financial analytics analysis...")
        
        # Step 1: Load data
        logger.info("Step 1: Loading data...")
        self.loader.create_sample_data()
        financials, projects, products = self.loader.load_data()
        
        # Step 2: Clean and process data
        logger.info("Step 2: Cleaning and processing data...")
        clean_financials = self.processor.clean_financials(financials)
        clean_projects = self.processor.clean_projects(projects)
        clean_products = self.processor.clean_products(products)
        
        # Step 3: Integrate data
        logger.info("Step 3: Integrating data...")
        integrated_df = self.processor.integrate_data(
            clean_financials, clean_projects, clean_products
        )
        
        # Step 4: Create summaries
        logger.info("Step 4: Creating summary tables...")
        summaries = self.processor.create_summary_tables(integrated_df)
        
        # Step 5: Train ML model
        logger.info("Step 5: Training ML model...")
        X, y = self.ml_model.prepare_features(integrated_df)
        metrics = self.ml_model.train_model(X, y)
        
        # Step 6: Generate reports
        logger.info("Step 6: Generating reports...")
        pdf_path = self.report_generator.generate_pdf_report(summaries)
        excel_path = self.report_generator.generate_excel_report(summaries)
        
        # Step 7: Save model
        logger.info("Step 7: Saving ML model...")
        self.ml_model.save_model('budget_deviation_model.pkl')
        
        # Display results
        self.display_results(summaries, metrics)
        
        logger.info("Analysis completed successfully!")
        return {
            'integrated_data': integrated_df,
            'summaries': summaries,
            'model_metrics': metrics,
            'pdf_report': pdf_path,
            'excel_report': excel_path
        }
    
    def display_results(self, summaries: dict, metrics: dict):
        """Display key results."""
        print("\n" + "="*60)
        print("FINANCIAL ANALYTICS DASHBOARD RESULTS")
        print("="*60)
        
        # KPIs
        kpis = summaries['kpis'].iloc[0]
        print("\nKEY PERFORMANCE INDICATORS:")
        print(f"Total Budget: ${kpis['total_budget']:,.0f}")
        print(f"Total Actual Spend: ${kpis['total_actual_spend']:,.0f}")
        print(f"Total Revenue: ${kpis['total_revenue']:,.0f}")
        print(f"Total Variance: ${kpis['total_variance']:,.0f}")
        print(f"Average Revenue Margin: {kpis['avg_revenue_margin']:.1f}%")
        print(f"Total Profit: ${kpis['total_profit']:,.0f}")
        
        # ML Model Results
        print("\nML MODEL PERFORMANCE:")
        print(f"Test RMSE: ${metrics['test_rmse']:,.0f}")
        print(f"Test R²: {metrics['test_r2']:.3f}")
        
        # Top Projects
        print("\nTOP 3 PROJECTS BY PROFIT:")
        project_summary = summaries['project_summary'].nlargest(3, 'Overall_Profit')
        for _, row in project_summary.iterrows():
            print(f"{row['Project']}: ${row['Overall_Profit']:,.0f}")
        
        print("\n" + "="*60)


def main():
    """Main execution function."""
    dashboard = FinancialAnalyticsDashboard()
    results = dashboard.run_complete_analysis()
    
    print("\nFiles generated:")
    print(f"- PDF Report: {results['pdf_report']}")
    print(f"- Excel Report: {results['excel_report']}")
    print(f"- ML Model: budget_deviation_model.pkl")


if __name__ == "__main__":
    main()
