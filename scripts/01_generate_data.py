"""
01_generate_data.py
====================
Generates 10,000+ synthetic sales records with realistic patterns.
Technology category is weighted to contribute ~40% of total revenue.
Intentional data quality issues are injected to demonstrate cleaning skills.
"""

import pandas as pd
import numpy as np
from faker import Faker
import random
import os
import warnings
warnings.filterwarnings("ignore")

fake = Faker("en_IN")
Faker.seed(42)
np.random.seed(42)
random.seed(42)

# ─── Configuration ──────────────────────────────────────────────
NUM_RECORDS = 10500
NUM_CUSTOMERS = 2000
DATE_START = "2021-01-01"
DATE_END = "2025-12-31"

# ─── Geography Mapping (India) ──────────────────────────────────
STATE_CITY_MAP = {
    "Maharashtra": ["Mumbai", "Pune", "Nagpur"],
    "Delhi": ["New Delhi"],
    "Karnataka": ["Bengaluru", "Mysuru"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "Telangana": ["Hyderabad"],
    "West Bengal": ["Kolkata"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara"],
    "Rajasthan": ["Jaipur", "Udaipur"],
    "Uttar Pradesh": ["Lucknow", "Noida", "Agra", "Varanasi"],
    "Madhya Pradesh": ["Bhopal", "Indore"],
    "Kerala": ["Kochi", "Thiruvananthapuram"],
    "Punjab": ["Chandigarh", "Ludhiana"],
    "Haryana": ["Gurugram", "Faridabad"],
    "Bihar": ["Patna"],
    "Odisha": ["Bhubaneswar"],
    "Assam": ["Guwahati"],
    "Jharkhand": ["Ranchi"],
    "Chhattisgarh": ["Raipur"],
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada"],
    "Uttarakhand": ["Dehradun"],
}

STATE_REGION_MAP = {
    "Maharashtra": "West", "Gujarat": "West", "Rajasthan": "West",
    "Madhya Pradesh": "West", "Chhattisgarh": "West", "Delhi": "North",
    "Uttar Pradesh": "North", "Punjab": "North", "Haryana": "North",
    "Uttarakhand": "North", "Bihar": "North", "Jharkhand": "North",
    "Karnataka": "South", "Tamil Nadu": "South", "Telangana": "South",
    "Kerala": "South", "Andhra Pradesh": "South",
    "West Bengal": "East", "Odisha": "East", "Assam": "East",
}

# ─── Product Catalog ────────────────────────────────────────────
PRODUCTS = {
    "Technology": {
        "Phones": [
            ("Samsung Galaxy S23", 65000), ("iPhone 15", 79900), ("OnePlus 12", 54999),
            ("Google Pixel 8", 52999), ("Xiaomi 14", 42999), ("Vivo X100", 48999),
        ],
        "Laptops": [
            ("Dell XPS 15", 125000), ("MacBook Air M2", 114900), ("HP Spectre x360", 109999),
            ("Lenovo ThinkPad X1", 135000), ("ASUS ZenBook 14", 89999), ("Acer Swift 5", 79999),
        ],
        "Accessories": [
            ("Logitech MX Master 3S", 8995), ("Apple AirPods Pro", 24900), ("Samsung Galaxy Buds", 12999),
            ("Sony WH-1000XM5", 29990), ("Boat Rockerz 550", 1799), ("JBL Charge 5", 13999),
        ],
        "Tablets": [
            ("iPad Air", 59900), ("Samsung Galaxy Tab S9", 72999), ("Lenovo Tab P12", 32999),
        ],
        "Monitors": [
            ("LG UltraWide 34", 45999), ("Dell UltraSharp 27", 38999), ("BenQ PD2700U", 42999),
            ("Samsung Odyssey G5", 28999),
        ],
    },
    "Furniture": {
        "Chairs": [
            ("ErgoFlex Executive Chair", 18999), ("Herman Miller Aeron", 89999),
            ("IKEA Markus Chair", 14999), ("Nilkamal Office Chair", 6999),
        ],
        "Desks": [
            ("Standing Desk Pro", 32999), ("IKEA Bekant Desk", 22999),
            ("Nilkamal Computer Table", 8999), ("WFH Adjustable Desk", 15999),
        ],
        "Bookcases": [
            ("Solid Wood Bookshelf", 12999), ("Metal Frame Bookcase", 7999),
            ("Wall Mounted Shelf Set", 4999),
        ],
        "Tables": [
            ("Conference Table 8-Seat", 45999), ("Round Meeting Table", 18999),
            ("Foldable Table", 5999),
        ],
        "Furnishings": [
            ("Desk Lamp LED", 2499), ("Ergonomic Footrest", 3499),
            ("Monitor Stand Riser", 1999), ("Cable Management Kit", 999),
        ],
    },
    "Office Supplies": {
        "Paper": [
            ("A4 Paper Ream 500 Sheets", 350), ("Legal Paper Ream", 420),
            ("Sticky Notes Pack", 199), ("Notebook Spiral A5", 149),
        ],
        "Binders": [
            ("Ring Binder A4", 299), ("Lever Arch File", 249),
            ("Document Folder Set", 399),
        ],
        "Art": [
            ("Whiteboard Marker Set", 349), ("Permanent Marker Pack", 249),
            ("Highlighter Set 6pc", 199),
        ],
        "Storage": [
            ("File Cabinet 3-Drawer", 8999), ("Desktop Organizer", 1499),
            ("Storage Box Set", 699),
        ],
        "Labels": [
            ("Label Maker Brother", 3499), ("Shipping Labels 100pk", 599),
            ("Color Label Sheets", 399),
        ],
        "Envelopes": [
            ("Business Envelope 100pk", 449), ("Padded Mailer 50pk", 899),
        ],
    },
}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_WEIGHTS = [0.5, 0.3, 0.2]

# Category weights — Technology gets higher weight for ~40% revenue contribution
CATEGORY_WEIGHTS = {"Technology": 0.40, "Furniture": 0.30, "Office Supplies": 0.30}

DISCOUNT_OPTIONS = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25]
DISCOUNT_WEIGHTS = [0.35, 0.20, 0.20, 0.12, 0.08, 0.05]


def generate_customers(n):
    """Generate a pool of unique customers."""
    customers = []
    for i in range(n):
        cust_id = f"CUST-{i+1:04d}"
        cust_name = fake.name()
        segment = np.random.choice(SEGMENTS, p=SEGMENT_WEIGHTS)
        state = random.choice(list(STATE_CITY_MAP.keys()))
        city = random.choice(STATE_CITY_MAP[state])
        region = STATE_REGION_MAP[state]
        customers.append({
            "Customer_ID": cust_id,
            "Customer_Name": cust_name,
            "Segment": segment,
            "State": state,
            "City": city,
            "Region": region,
        })
    return customers


def generate_records(num_records, customers):
    """Generate sales transaction records."""
    records = []
    dates = pd.date_range(start=DATE_START, end=DATE_END, freq="D")

    # Pre-calculate category selection probabilities
    categories = list(CATEGORY_WEIGHTS.keys())
    cat_probs = list(CATEGORY_WEIGHTS.values())

    for i in range(num_records):
        order_id = f"ORD-{i+1:05d}"

        # Random order date with slight weighting toward recent years
        order_date = np.random.choice(dates)
        ship_days = np.random.randint(1, 8)
        ship_date = order_date + pd.Timedelta(days=ship_days)

        # Customer
        customer = random.choice(customers)

        # Category selection (weighted for ~40% technology revenue)
        category = np.random.choice(categories, p=cat_probs)
        sub_categories = list(PRODUCTS[category].keys())
        sub_category = random.choice(sub_categories)

        # Product
        product_list = PRODUCTS[category][sub_category]
        product_name, base_price = random.choice(product_list)

        # Quantity — higher-priced items tend to have lower quantities
        if base_price > 50000:
            quantity = np.random.randint(1, 3)
        elif base_price > 10000:
            quantity = np.random.randint(1, 5)
        else:
            quantity = np.random.randint(1, 15)

        # Price variation (±10%)
        unit_price = round(base_price * np.random.uniform(0.90, 1.10), 2)

        # Discount
        discount = np.random.choice(DISCOUNT_OPTIONS, p=DISCOUNT_WEIGHTS)

        # Cost price (40-70% of unit price)
        cost_ratio = np.random.uniform(0.40, 0.70)
        cost_price = round(unit_price * cost_ratio, 2)

        # Calculated fields
        sales = round(unit_price * quantity * (1 - discount), 2)
        total_cost = round(cost_price * quantity, 2)
        profit = round(sales - total_cost, 2)
        profit_margin = round((profit / sales) * 100, 2) if sales > 0 else 0

        records.append({
            "Order_ID": order_id,
            "Order_Date": order_date,
            "Ship_Date": ship_date,
            "Customer_ID": customer["Customer_ID"],
            "Customer_Name": customer["Customer_Name"],
            "Segment": customer["Segment"],
            "Region": customer["Region"],
            "State": customer["State"],
            "City": customer["City"],
            "Category": category,
            "Sub_Category": sub_category,
            "Product_Name": product_name,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Discount": discount,
            "Cost_Price": cost_price,
            "Sales": sales,
            "Profit": profit,
            "Profit_Margin": profit_margin,
        })

    return pd.DataFrame(records)


def inject_quality_issues(df):
    """Inject realistic data quality issues for cleaning demonstration."""
    n = len(df)
    df_dirty = df.copy()

    print("\n📌 Injecting data quality issues...")

    # 1. Missing values (~5% in Customer_Name, Region, City)
    missing_indices_name = np.random.choice(n, size=int(n * 0.05), replace=False)
    missing_indices_region = np.random.choice(n, size=int(n * 0.04), replace=False)
    missing_indices_city = np.random.choice(n, size=int(n * 0.05), replace=False)
    df_dirty.loc[missing_indices_name, "Customer_Name"] = np.nan
    df_dirty.loc[missing_indices_region, "Region"] = np.nan
    df_dirty.loc[missing_indices_city, "City"] = np.nan
    print(f"   ✓ Injected missing values: {len(missing_indices_name)} names, "
          f"{len(missing_indices_region)} regions, {len(missing_indices_city)} cities")

    # 2. Duplicate rows (~3%)
    dup_indices = np.random.choice(n, size=int(n * 0.03), replace=False)
    duplicates = df_dirty.iloc[dup_indices].copy()
    df_dirty = pd.concat([df_dirty, duplicates], ignore_index=True)
    print(f"   ✓ Injected {len(duplicates)} duplicate rows")

    # 3. Inconsistent date formats (~2%)
    date_indices = np.random.choice(len(df_dirty), size=int(len(df_dirty) * 0.02), replace=False)
    for idx in date_indices:
        date_val = df_dirty.loc[idx, "Order_Date"]
        if isinstance(date_val, pd.Timestamp):
            # Convert to different format strings
            fmt = random.choice(["%d-%m-%Y", "%m/%d/%Y", "%d %b %Y"])
            df_dirty.loc[idx, "Order_Date"] = date_val.strftime(fmt)
    print(f"   ✓ Injected {len(date_indices)} inconsistent date formats")

    # 4. Negative quantities (~1%)
    neg_indices = np.random.choice(len(df_dirty), size=int(len(df_dirty) * 0.01), replace=False)
    df_dirty.loc[neg_indices, "Quantity"] = -abs(df_dirty.loc[neg_indices, "Quantity"])
    print(f"   ✓ Injected {len(neg_indices)} negative quantities")

    # 5. Outlier prices (~0.5%)
    outlier_indices = np.random.choice(len(df_dirty), size=int(len(df_dirty) * 0.005), replace=False)
    df_dirty.loc[outlier_indices, "Unit_Price"] = df_dirty.loc[outlier_indices, "Unit_Price"] * random.uniform(8, 15)
    print(f"   ✓ Injected {len(outlier_indices)} outlier prices")

    return df_dirty


def main():
    print("=" * 65)
    print("  SALES DATA GENERATOR")
    print("  Generating 10,000+ synthetic sales records")
    print("=" * 65)

    # Create output directories
    raw_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
    os.makedirs(raw_dir, exist_ok=True)

    # Generate customers
    print("\n👥 Generating customer pool...")
    customers = generate_customers(NUM_CUSTOMERS)
    print(f"   ✓ Created {NUM_CUSTOMERS} unique customers")

    # Generate records
    print("\n📦 Generating sales records...")
    df = generate_records(NUM_RECORDS, customers)
    print(f"   ✓ Generated {len(df)} clean records")

    # Show revenue distribution before injecting issues
    rev_by_cat = df.groupby("Category")["Sales"].sum()
    total_rev = rev_by_cat.sum()
    print("\n📊 Revenue Distribution (before quality issues):")
    for cat, rev in rev_by_cat.items():
        pct = (rev / total_rev) * 100
        print(f"   • {cat}: ₹{rev:,.2f} ({pct:.1f}%)")

    # Inject data quality issues
    df_dirty = inject_quality_issues(df)

    # Save raw data
    output_path = os.path.join(raw_dir, "sales_raw.csv")
    df_dirty.to_csv(output_path, index=False)
    print(f"\n💾 Raw dataset saved: {output_path}")
    print(f"   • Total rows: {len(df_dirty)}")
    print(f"   • Total columns: {len(df_dirty.columns)}")
    print(f"   • Missing values: {df_dirty.isnull().sum().sum()}")
    print(f"   • Duplicate rows: {df_dirty.duplicated().sum()}")

    print("\n" + "=" * 65)
    print("  ✅ Data generation complete!")
    print("=" * 65)


if __name__ == "__main__":
    main()
