#!/usr/bin/env python3
"""
Quick database explorer for the SQLite data warehouse
"""
import sqlite3
import pandas as pd

def explore_database():
    print("🔍 Exploring Data Warehouse")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect('./data/data_warehouse.db')
        
        # Get table list
        tables = pd.read_sql("""
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            ORDER BY name
        """, conn)
        
        print("📊 Tables in data warehouse:")
        for table in tables['name']:
            count = pd.read_sql(f"SELECT COUNT(*) as count FROM {table}", conn)
            print(f"   - {table}: {count['count'][0]:,} records")
        
        print(f"\n📈 Sample Analytics Queries:")
        
        # Top customers by spending
        print(f"\n1. Top 5 Customers by Spending:")
        top_customers = pd.read_sql("""
            SELECT 
                c.customer_id,
                c.first_name || ' ' || c.last_name as customer_name,
                COUNT(t.transaction_id) as order_count,
                SUM(t.total_amount) as total_spent
            FROM dim_customers c
            JOIN fact_transactions t ON c.customer_id = t.customer_id
            GROUP BY c.customer_id, customer_name
            ORDER BY total_spent DESC
            LIMIT 5
        """, conn)
        print(top_customers.to_string(index=False))
        
        # Support performance by category
        print(f"\n2. Support Performance by Category:")
        support_performance = pd.read_sql("""
            SELECT 
                category,
                COUNT(*) as ticket_count,
                ROUND(AVG(satisfaction_score), 2) as avg_satisfaction,
                ROUND(AVG(first_response_time), 2) as avg_response_hours
            FROM fact_support_tickets
            GROUP BY category
            ORDER BY avg_satisfaction DESC
        """, conn)
        print(support_performance.to_string(index=False))
        
        # Monthly sales trend
        print(f"\n3. Monthly Sales Trend:")
        monthly_sales = pd.read_sql("""
            SELECT 
                d.year,
                d.month,
                d.month_name,
                COUNT(*) as transaction_count,
                ROUND(SUM(t.total_amount), 2) as total_revenue
            FROM fact_transactions t
            JOIN dim_date d ON strftime('%Y%m%d', t.transaction_date) = d.date_key
            GROUP BY d.year, d.month, d.month_name
            ORDER BY d.year, d.month
        """, conn)
        print(monthly_sales.to_string(index=False))
        
        conn.close()
        
    except Exception as e:
        print(f"Error exploring database: {e}")

if __name__ == "__main__":
    explore_database()