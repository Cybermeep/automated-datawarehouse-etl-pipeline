# Data Warehouse Architecture

## System Overview
This automated data warehouse implements a multi-source ETL pipeline that combines e-commerce transaction data with customer support data into a unified analytics platform.

## Architecture Components

### Data Sources
- **E-commerce Transactions**: CSV files containing sales data, customer orders, product information
- **Customer Support**: MongoDB collections with ticket data, customer interactions, satisfaction scores

### ETL Pipeline


### Data Warehouse Schema
#### Star Schema Design
- **Fact Tables**: `fact_transactions`, `fact_support_tickets`
- **Dimension Tables**: `dim_customers`, `dim_products`, `dim_date`

### Technology Stack
- **Python 3.9+**: ETL orchestration and data processing
- **Pandas**: Data manipulation and transformation
- **SQLAlchemy**: Database abstraction and ORM
- **PostgreSQL**: Data warehouse storage
- **MongoDB**: Semi-structured data source
- **Docker**: Containerized deployment
- **Docker Compose**: Multi-service orchestration

## Data Flow

1. **Extraction Phase**
   - Read e-commerce data from CSV files
   - Query customer support data from MongoDB
   - Handle different data formats and structures

2. **Transformation Phase**
   - Data cleaning and validation
   - Schema alignment and normalization
   - Derived column creation
   - Data type conversion

3. **Quality Assurance Phase**
   - Completeness analysis
   - Validity checks
   - Outlier detection
   - Consistency validation

4. **Loading Phase**
   - Load to PostgreSQL data warehouse
   - Maintain referential integrity
   - Handle incremental updates

## Scalability Considerations

- **Modular Design**: Each component can scale independently
- **Batch Processing**: Suitable for large datasets
- **Incremental Loading**: Support for delta updates
- **Containerization**: Easy deployment and scaling