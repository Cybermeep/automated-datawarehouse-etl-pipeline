"""
Utility functions for the ETL pipeline
"""
import logging
from datetime import datetime
from typing import Any, Dict
import pandas as pd

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Configure logging for the ETL pipeline"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/etl_pipeline.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def format_timestamp() -> str:
    """Get current timestamp in standardized format"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculate_percentage(part: int, whole: int) -> float:
    """Calculate percentage safely"""
    if whole == 0:
        return 0.0
    return round((part / whole) * 100, 2)

def validate_config(config: Dict[str, Any]) -> bool:
    """Validate configuration dictionary"""
    required_keys = ['postgres', 'mongodb']
    
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing required config key: {key}")
    
    # Validate PostgreSQL config
    pg_required = ['host', 'port', 'database', 'user', 'password']
    for key in pg_required:
        if key not in config['postgres']:
            raise ValueError(f"Missing PostgreSQL config key: {key}")
    
    return True

def memory_usage_mb(df: pd.DataFrame) -> float:
    """Calculate memory usage of DataFrame in MB"""
    return round(df.memory_usage(deep=True).sum() / 1024 ** 2, 2)

def chunk_dataframe(df: pd.DataFrame, chunk_size: int = 1000):
    """Generator to yield DataFrame in chunks"""
    for i in range(0, len(df), chunk_size):
        yield df[i:i + chunk_size]