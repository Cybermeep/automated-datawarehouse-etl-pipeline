# API Reference

## ETLPipeline Class

### `ETLPipeline(config: Dict)`
Main ETL pipeline orchestrator.

**Parameters:**
- `config`: Dictionary containing database configuration

### `execute_pipeline()`
Executes the complete ETL workflow.

**Workflow:**
1. Initialize database connections
2. Extract data from all sources
3. Transform and clean data
4. Run data quality checks
5. Load to data warehouse

**Returns:** `None`

**Raises:**
- `ConnectionError`: If database connections fail
- `DataQualityError`: If quality thresholds not met

## DataGenerator Class

### `DataGenerator(seed: int = 42)`
Generates realistic sample data for testing.

**Parameters:**
- `seed`: Random seed for reproducible data generation

### `generate_ecommerce_data(num_transactions: int = 10000) -> pd.DataFrame`
Generates e-commerce transaction data.

**Parameters:**
- `num_transactions`: Number of transactions to generate

**Returns:** DataFrame with transaction data

### `generate_customer_support_data(num_tickets: int = 5000) -> List[Dict]`
Generates customer support ticket data.

**Parameters:**
- `num_tickets`: Number of support tickets to generate

**Returns:** List of ticket dictionaries

## DataQualityAuditor Class

### `audit_dataframe(df: pd.DataFrame, dataset_name: str) -> Dict`
Comprehensive data quality analysis.

**Parameters:**
- `df`: DataFrame to audit
- `dataset_name`: Identifier for the dataset

**Returns:** Dictionary with quality metrics and scores

### Quality Metrics Calculated:
- **Completeness**: Missing value analysis
- **Validity**: Data type and constraint validation
- **Consistency**: Uniqueness and duplication checks
- **Outliers**: Statistical anomaly detection

## Database Models

### `create_warehouse_tables(engine)`
Creates all data warehouse tables.

**Parameters:**
- `engine`: SQLAlchemy engine instance

**Tables Created:**
- `fact_transactions`, `fact_support_tickets`
- `dim_customers`, `dim_products`, `dim_date`

## Connection Utilities

### `get_postgres_connection() -> Engine`
Creates PostgreSQL connection.

**Returns:** SQLAlchemy engine instance

### `get_mongodb_connection() -> MongoClient`
Creates MongoDB connection.

**Returns:** PyMongo client instance