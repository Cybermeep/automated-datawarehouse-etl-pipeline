#!/usr/bin/env python3
"""
Simplified ETL pipeline that runs without Docker dependencies
"""
import sys
import os
import pandas as pd
import sqlite3
import json
from datetime import datetime

# Add src to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.data_generator import DataGenerator
    from src.data_quality_auditor import DataQualityAuditor
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running from the project root directory")
    sys.exit(1)

def run_simple_pipeline():
    print("🚀 Starting Simplified ETL Pipeline (No Docker Required)")
    print("=" * 60)
    
    # Create necessary directories
    os.makedirs('./data/raw', exist_ok=True)
    os.makedirs('./data/processed', exist_ok=True)
    os.makedirs('./logs', exist_ok=True)
    
    # Step 1: Generate sample data
    print("📊 Generating sample data...")
    try:
        generator = DataGenerator()
        generator.save_sample_data()
        print("✅ Sample data generated successfully")
    except Exception as e:
        print(f"❌ Error generating data: {e}")
        return
    
    # Step 2: Create SQLite database and load data
    print("💾 Creating SQLite data warehouse...")
    try:
        # Create SQLite connection
        conn = sqlite3.connect('./data/data_warehouse.db')
        
        # Load all generated data
        transactions_df = pd.read_csv('./data/raw/ecommerce_transactions.csv')
        customers_df = pd.read_csv('./data/raw/customers.csv') 
        products_df = pd.read_csv('./data/raw/products.csv')
        
        # Load JSON support tickets
        with open('./data/raw/customer_support_tickets.json', 'r') as f:
            support_data = json.load(f)
        support_tickets_df = pd.DataFrame(support_data)
        
        # Convert date columns
        transactions_df['transaction_date'] = pd.to_datetime(transactions_df['transaction_date'])
        support_tickets_df['created_date'] = pd.to_datetime(support_tickets_df['created_date'])
        support_tickets_df['updated_date'] = pd.to_datetime(support_tickets_df['updated_date'])
        
        # Save to SQLite
        transactions_df.to_sql('fact_transactions', conn, if_exists='replace', index=False)
        customers_df.to_sql('dim_customers', conn, if_exists='replace', index=False)
        products_df.to_sql('dim_products', conn, if_exists='replace', index=False)
        support_tickets_df.to_sql('fact_support_tickets', conn, if_exists='replace', index=False)
        
        # Create date dimension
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
        date_dim.to_sql('dim_date', conn, if_exists='replace', index=False)
        
        print("✅ Data warehouse created successfully")
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return
    finally:
        conn.close()
    
    # Step 3: Run data quality checks
    print("🔍 Running data quality checks...")
    try:
        auditor = DataQualityAuditor()
        
        reports = []
        reports.append(auditor.audit_dataframe(transactions_df, 'ecommerce_transactions'))
        reports.append(auditor.audit_dataframe(support_tickets_df, 'support_tickets'))
        reports.append(auditor.audit_dataframe(customers_df, 'customers'))
        reports.append(auditor.audit_dataframe(products_df, 'products'))
        
        auditor.save_report(reports, './data/processed/data_quality_report.json')
        print("✅ Data quality checks completed")
        
    except Exception as e:
        print(f"❌ Error in quality checks: {e}")
        return
    
    # Step 4: Show success summary
    print("\n" + "=" * 60)
    print("🎉 ETL PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"📁 Data Files Created:")
    print(f"   - Database: ./data/data_warehouse.db")
    print(f"   - Quality Report: ./data/processed/data_quality_report.json")
    print(f"   - Raw Data: ./data/raw/")
    
    print(f"\n📊 Data Summary:")
    print(f"   - Transactions: {len(transactions_df):,} records")
    print(f"   - Customers: {len(customers_df):,} records") 
    print(f"   - Products: {len(products_df):,} records")
    print(f"   - Support Tickets: {len(support_tickets_df):,} records")
    
    print(f"\n⭐ Quality Scores:")
    for report in reports:
        name = report['dataset_name']
        score = report['summary']['quality_score']
        print(f"   - {name}: {score}/100")
    
    print(f"\n🔍 Next Steps:")
    print(f"   1. Explore data: sqlite3 ./data/data_warehouse.db")
    print(f"   2. View quality report: ./data/processed/data_quality_report.json")
    print(f"   3. Run analytics queries (see README)")

if __name__ == "__main__":
    run_simple_pipeline()