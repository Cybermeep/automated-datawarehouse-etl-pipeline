"""
Database connection utilities
"""
from sqlalchemy import create_engine
from pymongo import MongoClient
import os

def get_postgres_connection():
    """Get PostgreSQL connection using SQLAlchemy"""
    connection_string = (
        f"postgresql://{os.getenv('POSTGRES_USER', 'admin')}:"
        f"{os.getenv('POSTGRES_PASSWORD', 'password')}@"
        f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
        f"{os.getenv('POSTGRES_PORT', '5432')}/"
        f"{os.getenv('POSTGRES_DB', 'data_warehouse')}"
    )
    
    return create_engine(connection_string)

def get_mongodb_connection():
    """Get MongoDB connection"""
    connection_string = (
        f"mongodb://{os.getenv('MONGO_USER', 'admin')}:"
        f"{os.getenv('MONGO_PASSWORD', 'password')}@"
        f"{os.getenv('MONGO_HOST', 'localhost')}:"
        f"{os.getenv('MONGO_PORT', '27017')}/"
    )
    
    return MongoClient(connection_string)