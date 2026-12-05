import sqlite3
import pandas as pd
import random
from datetime import datetime, timedelta

def create_sample_db(db_name="sales_data.db"):
    conn = sqlite3.connect(db_name)
    
    regions = ["North America", "Europe", "Asia-Pacific", "Latin America"]
    categories = {
        "Technology": ["Laptops", "Smartphones", "Monitors", "Accessories"],
        "Furniture": ["Office Chairs", "Standing Desks", "Bookcases"],
        "Office Supplies": ["Paper", "Binders", "Storage", "Art Supplies"]
    }
    segments = ["Consumer", "Corporate", "Home Office"]
    
    rows = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(1, 1501):
        order_date = start_date + timedelta(days=random.randint(0, 720))
        region = random.choice(regions)
        category = random.choice(list(categories.keys()))
        sub_category = random.choice(categories[category])
        segment = random.choice(segments)
        quantity = random.randint(1, 12)
        unit_price = round(random.uniform(15.0, 1200.0), 2)
        sales = round(quantity * unit_price, 2)
        discount = random.choice([0.0, 0.05, 0.1, 0.15, 0.2])
        profit = round(sales * random.uniform(0.08, 0.32) - (sales * discount * 0.5), 2)
        
        rows.append((
            f"ORD-{10000+i}",
            order_date.strftime("%Y-%m-%d"),
            region,
            segment,
            category,
            sub_category,
            quantity,
            sales,
            discount,
            profit
        ))
        
    df = pd.DataFrame(rows, columns=[
        "order_id", "order_date", "region", "segment", 
        "category", "sub_category", "quantity", "sales", "discount", "profit"
    ])
    
    df.to_sql("sales_records", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Database '{db_name}' successfully seeded with {len(df)} records.")

if __name__ == "__main__":
    create_sample_db()