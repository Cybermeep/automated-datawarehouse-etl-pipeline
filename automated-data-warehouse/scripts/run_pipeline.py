#!/usr/bin/env python3
"""
Main script to run the ETL pipeline
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.etl_pipeline import ETLPipeline
from src.data_generator import DataGenerator
import argparse

def main():
    parser = argparse.ArgumentParser(description='Run ETL Pipeline')
    parser.add_argument('--generate-data', action='store_true', help='Generate sample data first')
    parser.add_argument('--skip-quality', action='store_true', help='Skip data quality checks')
    
    args = parser.parse_args()
    
    if args.generate_data:
        print("Generating sample data...")
        generator = DataGenerator()
        generator.save_sample_data()
    
    print("Starting ETL pipeline...")
    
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
    
    print("ETL pipeline completed successfully!")

if __name__ == "__main__":
    main()