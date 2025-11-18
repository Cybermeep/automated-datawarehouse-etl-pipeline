"""
SQLAlchemy models for data warehouse schema
"""
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy import ForeignKey, Date

def create_warehouse_tables(engine):
    """Create data warehouse tables using SQLAlchemy"""
    metadata = MetaData()
    
    # Dimension Tables
    dim_customers = Table(
        'dim_customers', metadata,
        Column('customer_id', Integer, primary_key=True),
        Column('first_name', String(50)),
        Column('last_name', String(50)),
        Column('email', String(100)),
        Column('phone', String(20)),
        Column('address', Text),
        Column('city', String(50)),
        Column('state', String(50)),
        Column('zip_code', String(10)),
        Column('country', String(50)),
        Column('join_date', Date),
        Column('loyalty_tier', String(20))
    )
    
    dim_products = Table(
        'dim_products', metadata,
        Column('product_id', Integer, primary_key=True),
        Column('name', String(100)),
        Column('category', String(50)),
        Column('price', Float),
        Column('cost', Float),
        Column('supplier', String(100)),
        Column('created_date', Date)
    )
    
    dim_date = Table(
        'dim_date', metadata,
        Column('date_key', Integer, primary_key=True),
        Column('full_date', Date),
        Column('year', Integer),
        Column('quarter', Integer),
        Column('month', Integer),
        Column('month_name', String(20)),
        Column('day', Integer),
        Column('day_name', String(20)),
        Column('week_of_year', Integer),
        Column('is_weekend', Boolean)
    )
    
    # Fact Tables
    fact_transactions = Table(
        'fact_transactions', metadata,
        Column('transaction_id', String(50), primary_key=True),
        Column('customer_id', Integer, ForeignKey('dim_customers.customer_id')),
        Column('product_id', Integer, ForeignKey('dim_products.product_id')),
        Column('transaction_date', DateTime),
        Column('quantity', Integer),
        Column('unit_price', Float),
        Column('total_amount', Float),
        Column('payment_method', String(50)),
        Column('status', String(20)),
        Column('shipping_address', Text),
        Column('year', Integer),
        Column('month', Integer),
        Column('day', Integer),
        Column('is_weekend', Boolean)
    )
    
    fact_support_tickets = Table(
        'fact_support_tickets', metadata,
        Column('ticket_id', String(20), primary_key=True),
        Column('customer_id', Integer, ForeignKey('dim_customers.customer_id')),
        Column('category', String(50)),
        Column('priority', String(20)),
        Column('status', String(20)),
        Column('subject', String(200)),
        Column('description', Text),
        Column('created_date', DateTime),
        Column('updated_date', DateTime),
        Column('assigned_agent', String(100)),
        Column('satisfaction_score', Integer),
        Column('first_response_time', Float),
        Column('resolution_time', Float),
        Column('related_transaction_id', String(50)),
        Column('ticket_age_days', Integer),
        Column('resolution_efficiency', Float),
        Column('is_urgent', Boolean),
        Column('is_resolved', Boolean)
    )
    
    # Create all tables
    metadata.create_all(engine)