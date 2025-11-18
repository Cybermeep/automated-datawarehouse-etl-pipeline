"""
Data Generator for E-commerce and Customer Support sample data
"""
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import json
import random
from typing import Dict, List, Any

fake = Faker()

class DataGenerator:
    def __init__(self, seed: int = 42):
        self.fake = Faker()
        self.fake.seed_instance(seed)
        np.random.seed(seed)
        random.seed(seed)
        
        # Initialize sample data
        self.products = self._generate_products()
        self.customers = self._generate_customers()
        
    def _generate_products(self) -> List[Dict]:
        """Generate sample product catalog"""
        categories = ['Electronics', 'Clothing', 'Home & Garden', 'Books', 'Sports']
        products = []
        
        for i in range(100):
            category = random.choice(categories)
            base_price = round(random.uniform(10, 1000), 2)
            
            products.append({
                'product_id': i + 1,
                'name': f"{category} Product {i+1}",
                'category': category,
                'price': base_price,
                'cost': round(base_price * random.uniform(0.3, 0.7), 2),
                'supplier': self.fake.company(),
                'created_date': self.fake.date_between(start_date='-2y', end_date='today')
            })
            
        return products
    
    def _generate_customers(self) -> List[Dict]:
        """Generate sample customer data"""
        customers = []
        
        for i in range(500):
            join_date = self.fake.date_between(start_date='-3y', end_date='today')
            customers.append({
                'customer_id': i + 1,
                'first_name': self.fake.first_name(),
                'last_name': self.fake.last_name(),
                'email': self.fake.email(),
                'phone': self.fake.phone_number(),
                'address': self.fake.address(),
                'city': self.fake.city(),
                'state': self.fake.state(),
                'zip_code': self.fake.zipcode(),
                'country': 'US',
                'join_date': join_date,
                'loyalty_tier': random.choice(['Bronze', 'Silver', 'Gold', 'Platinum'])
            })
            
        return customers
    
    def generate_ecommerce_data(self, num_transactions: int = 10000) -> pd.DataFrame:
        """Generate e-commerce transaction data"""
        transactions = []
        
        for _ in range(num_transactions):
            customer = random.choice(self.customers)
            product = random.choice(self.products)
            transaction_date = self.fake.date_time_between(
                start_date='-1y', end_date='now'
            )
            
            quantity = random.randint(1, 5)
            unit_price = product['price']
            total_amount = quantity * unit_price
            
            transactions.append({
                'transaction_id': self.fake.uuid4(),
                'customer_id': customer['customer_id'],
                'product_id': product['product_id'],
                'transaction_date': transaction_date,
                'quantity': quantity,
                'unit_price': unit_price,
                'total_amount': total_amount,
                'payment_method': random.choice(['Credit Card', 'PayPal', 'Apple Pay', 'Google Pay']),
                'status': random.choice(['Completed', 'Pending', 'Failed', 'Refunded']),
                'shipping_address': customer['address']
            })
            
        return pd.DataFrame(transactions)
    
    def generate_customer_support_data(self, num_tickets: int = 5000) -> List[Dict]:
        """Generate customer support ticket data"""
        tickets = []
        
        categories = ['Billing', 'Technical', 'Shipping', 'Product', 'Account']
        priorities = ['Low', 'Medium', 'High', 'Urgent']
        statuses = ['Open', 'In Progress', 'Resolved', 'Closed']
        
        for i in range(num_tickets):
            customer = random.choice(self.customers)
            created_date = self.fake.date_time_between(start_date='-1y', end_date='now')
            
            # Some tickets might not have associated transactions
            has_transaction = random.random() > 0.3
            
            ticket = {
                'ticket_id': f"TKT{10000 + i}",
                'customer_id': customer['customer_id'],
                'category': random.choice(categories),
                'priority': random.choice(priorities),
                'status': random.choice(statuses),
                'subject': f"Issue with {random.choice(['order', 'product', 'service', 'account'])}",
                'description': self.fake.paragraph(nb_sentences=3),
                'created_date': created_date,
                'updated_date': created_date + timedelta(hours=random.randint(1, 72)),
                'assigned_agent': self.fake.name(),
                'satisfaction_score': random.randint(1, 5) if random.random() > 0.4 else None,
                'first_response_time': random.randint(1, 48),  # hours
                'resolution_time': random.randint(1, 168) if random.random() > 0.6 else None
            }
            
            if has_transaction:
                ticket['related_transaction_id'] = self.fake.uuid4()
                
            tickets.append(ticket)
            
        return tickets
    
    def save_sample_data(self, output_dir: str = './data/raw'):
        """Generate and save all sample data"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate data
        ecommerce_df = self.generate_ecommerce_data(10000)
        support_data = self.generate_customer_support_data(5000)
        
        # Save to files
        ecommerce_df.to_csv(f'{output_dir}/ecommerce_transactions.csv', index=False)
        
        with open(f'{output_dir}/customer_support_tickets.json', 'w') as f:
            json.dump(support_data, f, indent=2, default=str)
        
        # Save reference data
        pd.DataFrame(self.products).to_csv(f'{output_dir}/products.csv', index=False)
        pd.DataFrame(self.customers).to_csv(f'{output_dir}/customers.csv', index=False)
        
        print(f"Sample data generated in {output_dir}")
        print(f"- E-commerce transactions: {len(ecommerce_df)} records")
        print(f"- Customer support tickets: {len(support_data)} records")
        print(f"- Products: {len(self.products)} records")
        print(f"- Customers: {len(self.customers)} records")

if __name__ == "__main__":
    generator = DataGenerator()
    generator.save_sample_data()