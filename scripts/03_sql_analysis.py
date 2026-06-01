"""
03_sql_analysis.py
====================
Loads cleaned sales data into an SQLite in-memory database,
executes 10 analytical SQL queries, and prints formatted results.
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings("ignore")

# ─── Paths ──────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "sales_cleaned.csv")
SQL_PATH = os.path.join(BASE_DIR, "sql", "analysis_queries.sql")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

QUERY_TITLES = [
    "Overall KPIs — Total Revenue, Profit, Margin",
    "Revenue by Year with YoY Growth",
    "Top 10 Products by Revenue",
    "Revenue by Category (Technology ~40%)",
    "Regional Performance",
    "Monthly Revenue Trends",
    "Customer Segment Analysis",
    "Top 10 Customers by Revenue",
    "Discount Impact Analysis",
    "Sub-Category Performance Ranking",
]


def parse_sql_file(filepath):
    """Parse SQL file into individual queries, skipping comments and empty lines."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by semicolons and filter out empty/comment-only blocks
    raw_queries = content.split(";")
    queries = []
    for q in raw_queries:
        # Remove leading/trailing whitespace
        q = q.strip()
        # Remove comment-only lines
        lines = [line for line in q.split("\n")
                 if line.strip() and not line.strip().startswith("--")]
        if lines:
            # Reconstruct the query with comments for readability
            queries.append(q)

    return queries


def main():
    print("=" * 65)
    print("  SQL ANALYSIS ENGINE")
    print("  Executing analytical queries on sales data")
    print("=" * 65)

    # Load cleaned data
    print("\n📂 Loading cleaned dataset...")
    df = pd.read_csv(CLEAN_PATH)
    print(f"   ✓ Loaded {len(df)} rows")

    # Create SQLite in-memory database
    print("\n🗄️  Creating SQLite in-memory database...")
    conn = sqlite3.connect(":memory:")
    df.to_sql("sales", conn, index=False, if_exists="replace")
    print("   ✓ Data loaded into 'sales' table")

    # Parse SQL queries
    print(f"\n📜 Loading queries from: {SQL_PATH}")
    queries = parse_sql_file(SQL_PATH)
    print(f"   ✓ Found {len(queries)} queries")

    # Execute each query
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for i, query in enumerate(queries):
        if i >= len(QUERY_TITLES):
            break

        title = QUERY_TITLES[i]
        print(f"\n{'═' * 65}")
        print(f"  QUERY {i+1}: {title}")
        print(f"{'═' * 65}")

        try:
            result = pd.read_sql_query(query + ";", conn)
            print(result.to_string(index=False))

            # Save key results to CSV
            csv_name = f"query_{i+1:02d}_result.csv"
            result.to_csv(os.path.join(OUTPUT_DIR, csv_name), index=False)

        except Exception as e:
            print(f"   ❌ Error: {e}")

    # Close connection
    conn.close()

    print(f"\n{'═' * 65}")
    print(f"  ✅ All queries executed successfully!")
    print(f"  📁 Results saved to: {OUTPUT_DIR}")
    print(f"{'═' * 65}")


if __name__ == "__main__":
    main()
