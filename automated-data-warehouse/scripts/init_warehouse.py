#!/usr/bin/env python3
"""
Initialize the data warehouse with sample data
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_generator import DataGenerator
from src.database.connections import get_postgres_connection
from src.database.models import create_warehouse_tables

def initialize_warehouse():
    print("Initializing data warehouse...")
    
    # Generate sample data
    generator = DataGenerator()
    generator.save_sample_data()
    
    # Initialize database tables
    engine = get_postgres_connection()
    create_warehouse_tables(engine)
    
    print("Data warehouse initialized successfully!")
    print("Sample data generated in ./data/raw/")
    print("Database tables created")

if __name__ == "__main__":
    initialize_warehouse()