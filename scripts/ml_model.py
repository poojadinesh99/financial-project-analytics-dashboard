"""Machine learning model for budget deviation prediction."""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import logging
from typing import Dict, Any, Tuple, Optional
import warnings

from config import RANDOM_STATE, TEST_SIZE

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BudgetDeviationModel:
    """ML model for predicting budget deviation in projects."""
    
    def __init__(self):
        """Initialize the budget deviation model."""
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        self.is_trained = False
        
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features and target for model training.
        
        Args:
            df: Integrated DataFrame with all features
            
        Returns:
            Tuple of (features_df, target_series)
        """
        # Select relevant features
        feature_cols = [
            'Budget', 'Revenue', 'Department', 'Duration_Days',
            'Total_Product_Revenue', 'Total_Product_Cost',
            'Units_Sold', 'Unit_Price', 'Cost_Per_Unit'
        ]
        
        # Filter available columns
        available_features = [col for col in feature_cols if col in df.columns]
        
        # Create feature DataFrame
        features_df = df[available_features].copy()
        
        # Handle categorical variables
        if 'Department' in features_df.columns:
            features_df = pd.get_dummies(features_df, columns=['Department'], prefix='dept')
        
        # Handle missing values
        features_df = features_df.fillna(0)
        
        # Target variable (budget deviation)
        target = df['Budget_Variance'].copy()
        
        # Remove any infinite values
        features_df = features_df.replace([np.inf, -np.inf], np.nan).fillna(0)
        target = target.replace([np.inf, -np.inf], np.nan).fillna(0)
        
        self.feature_names = features_df.columns.tolist()
        
        return features_df, target
    
    def train_model(self, X: pd.DataFrame, y: pd.Series, tune_hyperparameters: bool = True) -> Dict[str, float]:
        """
        Train the budget deviation prediction model.
        
        Args:
            X: Feature DataFrame
            y: Target series
            tune_hyperparameters: Whether to perform hyperparameter tuning
            
        Returns:
            Dictionary with model performance metrics
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Initialize model
        if tune_hyperparameters:
            # Define parameter grid
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            
            # Grid search
            base_model = RandomForestRegressor(random_state=RANDOM_STATE)
            grid_search = GridSearchCV(
                base_model, param_grid, cv=5, scoring='neg_mean_squared_error', n_jobs=-1
            )
            grid_search.fit(X_train_scaled, y_train)
            
            self.model = grid_search.best_estimator_
            logger.info(f"Best parameters: {grid_search.best_params_}")
        else:
            self.model = RandomForestRegressor(
                n_estimators=200, max_depth=20, random_state=RANDOM_STATE
            )
            self.model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        # Calculate metrics
        metrics = {
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
            'train_r2': r2_score(y_train, y_pred_train),
            'test_r2': r2_score(y_test, y_pred_test)
        }
        
        self.is_trained = True
        
        logger.info(f"Model training completed. Test RMSE: {metrics['test_rmse']:.2f}")
        return metrics
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance from the trained model.
        
        Returns:
            DataFrame with feature importance scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before getting feature importance")
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def predict_deviation(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predict budget deviation for new data.
        
        Args:
            X: Feature DataFrame
            
        Returns:
            Array of predicted deviations
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def plot_feature_importance(self, save_path: Optional[str] = None) -> None:
        """
        Plot feature importance.
        
        Args:
            save_path: Optional path to save the plot
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before plotting")
        
        importance_df = self.get_feature_importance()
        
        plt.figure(figsize=(10, 6))
        sns.barplot(data=importance_df.head(10), x='importance', y='feature')
        plt.title('Top 10 Feature Importances for Budget Deviation Prediction')
        plt.xlabel('Importance Score')
        plt.ylabel('Features')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Saved feature importance plot to {save_path}")
        
        plt.show()
    
    def plot_predictions_vs_actual(self, X: pd.DataFrame, y: pd.Series, save_path: Optional[str] = None) -> None:
        """
        Plot predictions vs actual values.
        
        Args:
            X: Feature DataFrame
            y: Actual target values
            save_path: Optional path to save the plot
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before plotting")
        
        # Make predictions
        predictions = self.predict_deviation(X)
        
        plt.figure(figsize=(10, 6))
        plt.scatter(y, predictions, alpha=0.6)
        plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
        plt.xlabel('Actual Budget Deviation')
        plt.ylabel('Predicted Budget Deviation')
        plt.title('Predicted vs Actual Budget Deviation')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Saved predictions plot to {save_path}")
        
        plt.show()
    
    def save_model(self, filepath: str) -> None:
        """
        Save the trained model to disk.
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load a trained model from disk.
        
        Args:
            filepath: Path to load the model from
        """
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.is_trained = True
        
        logger.info(f"Model loaded from {filepath}")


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
    
    # Train model
    model = BudgetDeviationModel()
    X, y = model.prepare_features(integrated_df)
    
    metrics = model.train_model(X, y)
    
    print("Model training completed!")
    print(f"Test RMSE: {metrics['test_rmse']:.2f}")
    print(f"Test R²: {metrics['test_r2']:.3f}")
    
    # Save model
    model.save_model('budget_deviation_model.pkl')
