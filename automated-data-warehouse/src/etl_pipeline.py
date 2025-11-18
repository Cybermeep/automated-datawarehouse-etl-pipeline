"""
Main ETL Pipeline for Automated Data Warehouse
"""
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import sys
import os

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.connections import get_postgres_connection, get_mongodb_connection
from src.database.models import create_warehouse_tables
from src.data_quality_auditor import DataQualityAuditor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ETLPipeline:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.postgres_engine = None
        self.mongo_client = None
        self.dq_auditor = DataQualityAuditor()
        
    def initialize_connections(self):
        """Initialize database connections"""
        try:
            # PostgreSQL Data Warehouse
            self.postgres_engine = get_postgres_connection()
            logger.info("Connected to PostgreSQL Data Warehouse")
            
            # MongoDB Source
            self.mongo_client = get_mongodb_connection()
            logger.info("Connected to MongoDB Source")
            
            # Create warehouse tables
            create_warehouse_tables(self.postgres_engine)
            logger.info("Data warehouse tables initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize connections: {e}")
            raise
    
    def extract_ecommerce_data(self) -> pd.DataFrame:
        """Extract e-commerce data from CSV files"""
        try:
            df = pd.read_csv('./data/raw/ecommerce_transactions.csv')
            logger.info(f"Extracted {len(df)} e-commerce transactions")
            return df
        except Exception as e:
            logger.error(f"Failed to extract e-commerce data: {e}")
            raise
    
    def extract_support_data(self) -> List[Dict]:
        """Extract customer support data from MongoDB"""
        try:
            db = self.mongo_client['customer_support']
            collection = db['tickets']
            
            # Get all tickets from last 30 days
            cutoff_date = datetime.now() - pd.Timedelta(days=30)
            tickets = list(collection.find({
                'updated_date': {'$gte': cutoff_date}
            }))
            
            # Remove MongoDB _id field
            for ticket in tickets:
                ticket.pop('_id', None)
                
            logger.info(f"Extracted {len(tickets)} customer support tickets")
            return tickets
            
        except Exception as e:
            logger.error(f"Failed to extract support data: {e}")
            raise
    
    def transform_ecommerce_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform e-commerce data"""
        try:
            # Data cleaning
            df['transaction_date'] = pd.to_datetime(df['transaction_date'])
            df['total_amount'] = pd.to_numeric(df['total_amount'], errors='coerce')
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
            
            # Handle missing values
            df['status'].fillna('Unknown', inplace=True)
            df['payment_method'].fillna('Unknown', inplace=True)
            
            # Add derived columns
            df['year'] = df['transaction_date'].dt.year
            df['month'] = df['transaction_date'].dt.month
            df['day'] = df['transaction_date'].dt.day
            df['is_weekend'] = df['transaction_date'].dt.dayofweek >= 5
            
            # Data validation
            df = df[df['total_amount'] > 0]  # Remove invalid transactions
            df = df[df['quantity'] > 0]      # Remove invalid quantities
            
            logger.info("E-commerce data transformation completed")
            return df
            
        except Exception as e:
            logger.error(f"Failed to transform e-commerce data: {e}")
            raise
    
    def transform_support_data(self, tickets: List[Dict]) -> pd.DataFrame:
        """Transform customer support data"""
        try:
            df = pd.DataFrame(tickets)
            
            # Data cleaning
            df['created_date'] = pd.to_datetime(df['created_date'])
            df['updated_date'] = pd.to_datetime(df['updated_date'])
            
            # Handle missing values
            df['satisfaction_score'].fillna(0, inplace=True)
            df['first_response_time'].fillna(df['first_response_time'].median(), inplace=True)
            df['resolution_time'].fillna(df['resolution_time'].median(), inplace=True)
            
            # Add derived columns
            df['ticket_age_days'] = (datetime.now() - df['created_date']).dt.days
            df['resolution_efficiency'] = df['first_response_time'] / df['resolution_time']
            
            # Categorize tickets
            df['is_urgent'] = df['priority'] == 'Urgent'
            df['is_resolved'] = df['status'].isin(['Resolved', 'Closed'])
            
            logger.info("Support data transformation completed")
            return df
            
        except Exception as e:
            logger.error(f"Failed to transform support data: {e}")
            raise
    
    def load_to_warehouse(self, ecommerce_df: pd.DataFrame, support_df: pd.DataFrame):
        """Load transformed data into data warehouse"""
        try:
            # Load fact tables
            ecommerce_df.to_sql(
                'fact_transactions', 
                self.postgres_engine, 
                if_exists='replace', 
                index=False,
                method='multi'
            )
            
            support_df.to_sql(
                'fact_support_tickets',
                self.postgres_engine,
                if_exists='replace',
                index=False,
                method='multi'
            )
            
            # Load dimension tables from source files
            customers_df = pd.read_csv('./data/raw/customers.csv')
            products_df = pd.read_csv('./data/raw/products.csv')
            
            customers_df.to_sql(
                'dim_customers',
                self.postgres_engine,
                if_exists='replace',
                index=False
            )
            
            products_df.to_sql(
                'dim_products',
                self.postgres_engine,
                if_exists='replace',
                index=False
            )
            
            # Create date dimension
            self._create_date_dimension()
            
            logger.info("Data loaded successfully into warehouse")
            
        except Exception as e:
            logger.error(f"Failed to load data to warehouse: {e}")
            raise
    
    def _create_date_dimension(self):
        """Create date dimension table"""
        try:
            # Generate date range for the past 2 years
            dates = pd.date_range(start='2022-01-01', end=datetime.now(), freq='D')
            
            date_dim = pd.DataFrame({
                'date_key': dates.strftime('%Y%m%d').astype(int),
                'full_date': dates,
                'year': dates.year,
                'quarter': dates.quarter,
                'month': dates.month,
                'month_name': dates.strftime('%B'),
                'day': dates.day,
                'day_name': dates.strftime('%A'),
                'week_of_year': dates.isocalendar().week,
                'is_weekend': dates.dayofweek >= 5
            })
            
            date_dim.to_sql(
                'dim_date',
                self.postgres_engine,
                if_exists='replace',
                index=False
            )
            
            logger.info("Date dimension created successfully")
            
        except Exception as e:
            logger.error(f"Failed to create date dimension: {e}")
            raise
    
    def run_data_quality_checks(self, ecommerce_df: pd.DataFrame, support_df: pd.DataFrame):
        """Run comprehensive data quality checks"""
        try:
            logger.info("Running data quality checks...")
            
            # Check e-commerce data
            ecommerce_report = self.dq_auditor.audit_dataframe(
                ecommerce_df, 
                'ecommerce_transactions'
            )
            
            # Check support data
            support_report = self.dq_auditor.audit_dataframe(
                support_df, 
                'support_tickets'
            )
            
            # Save quality reports
            self.dq_auditor.save_report(
                [ecommerce_report, support_report],
                './data/processed/data_quality_report.json'
            )
            
            logger.info("Data quality checks completed")
            
        except Exception as e:
            logger.error(f"Data quality checks failed: {e}")
            raise
    
    def execute_pipeline(self):
        """Execute complete ETL pipeline"""
        try:
            logger.info("Starting ETL Pipeline...")
            
            # Initialize
            self.initialize_connections()
            
            # Extract
            ecommerce_data = self.extract_ecommerce_data()
            support_data = self.extract_support_data()
            
            # Transform
            transformed_ecommerce = self.transform_ecommerce_data(ecommerce_data)
            transformed_support = self.transform_support_data(support_data)
            
            # Data Quality Check
            self.run_data_quality_checks(transformed_ecommerce, transformed_support)
            
            # Load
            self.load_to_warehouse(transformed_ecommerce, transformed_support)
            
            logger.info("ETL Pipeline completed successfully!")
            
        except Exception as e:
            logger.error(f"ETL Pipeline failed: {e}")
            raise
        finally:
            # Cleanup
            if self.mongo_client:
                self.mongo_client.close()

def main():
    """Main execution function"""
    config = {
        'postgres': {
            'host': 'localhost',
            'port': 5432,
            'database': 'data_warehouse',
            'user': 'admin',
            'password': 'password'
        },
        'mongodb': {
            'host': 'localhost',
            'port': 27017,
            'database': 'customer_support',
            'user': 'admin',
            'password': 'password'
        }
    }
    
    pipeline = ETLPipeline(config)
    pipeline.execute_pipeline()

if __name__ == "__main__":
    main()