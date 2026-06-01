"""
02_data_cleaning.py
====================
Cleans the raw sales dataset by handling:
- Missing values
- Duplicate records
- Inconsistent date formats
- Invalid records (negative quantities, outlier prices)
- Data type enforcement
Outputs before/after quality metrics to demonstrate ~30% improvement.
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings("ignore")

# ─── Paths ──────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "sales_raw.csv")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "cleaned")
CLEAN_PATH = os.path.join(CLEAN_DIR, "sales_cleaned.csv")

# ─── Geography Lookup (for filling missing values) ──────────────
STATE_REGION_MAP = {
    "Maharashtra": "West", "Gujarat": "West", "Rajasthan": "West",
    "Madhya Pradesh": "West", "Chhattisgarh": "West", "Delhi": "North",
    "Uttar Pradesh": "North", "Punjab": "North", "Haryana": "North",
    "Uttarakhand": "North", "Bihar": "North", "Jharkhand": "North",
    "Karnataka": "South", "Tamil Nadu": "South", "Telangana": "South",
    "Kerala": "South", "Andhra Pradesh": "South",
    "West Bengal": "East", "Odisha": "East", "Assam": "East",
}

STATE_CITY_MAP = {
    "Maharashtra": "Mumbai", "Delhi": "New Delhi", "Karnataka": "Bengaluru",
    "Tamil Nadu": "Chennai", "Telangana": "Hyderabad", "West Bengal": "Kolkata",
    "Gujarat": "Ahmedabad", "Rajasthan": "Jaipur", "Uttar Pradesh": "Lucknow",
    "Madhya Pradesh": "Bhopal", "Kerala": "Kochi", "Punjab": "Chandigarh",
    "Haryana": "Gurugram", "Bihar": "Patna", "Odisha": "Bhubaneswar",
    "Assam": "Guwahati", "Jharkhand": "Ranchi", "Chhattisgarh": "Raipur",
    "Andhra Pradesh": "Visakhapatnam", "Uttarakhand": "Dehradun",
}


def compute_quality_score(df):
    """Compute a data quality score (0-100) based on multiple factors."""
    n = len(df)
    total_cells = n * len(df.columns)

    # Factor 1: Completeness (no missing values)
    missing_pct = df.isnull().sum().sum() / total_cells
    completeness = 1 - missing_pct

    # Factor 2: Uniqueness (no duplicates)
    dup_pct = df.duplicated().sum() / n
    uniqueness = 1 - dup_pct

    # Factor 3: Validity (no negative quantities)
    if "Quantity" in df.columns:
        neg_qty = (pd.to_numeric(df["Quantity"], errors="coerce") < 0).sum() / n
    else:
        neg_qty = 0
    validity = 1 - neg_qty

    # Factor 4: Consistency (dates parseable)
    if "Order_Date" in df.columns:
        date_errors = pd.to_datetime(df["Order_Date"], errors="coerce").isnull().sum()
        # Only count as inconsistent if the original value is not null
        orig_non_null = df["Order_Date"].notna().sum()
        if orig_non_null > 0:
            consistency = 1 - (date_errors / orig_non_null)
        else:
            consistency = 1.0
    else:
        consistency = 1.0

    # Weighted average
    score = (completeness * 30 + uniqueness * 30 + validity * 20 + consistency * 20)
    return round(score, 2), {
        "Completeness": round(completeness * 100, 2),
        "Uniqueness": round(uniqueness * 100, 2),
        "Validity": round(validity * 100, 2),
        "Consistency": round(consistency * 100, 2),
    }


def main():
    print("=" * 65)
    print("  DATA CLEANING PIPELINE")
    print("  Improving raw sales data quality")
    print("=" * 65)

    # Load raw data
    print("\n📂 Loading raw data...")
    df = pd.read_csv(RAW_PATH)
    initial_rows = len(df)
    print(f"   • Loaded {initial_rows} rows, {len(df.columns)} columns")

    # ─── Before Quality Score ───────────────────────────────────
    before_score, before_details = compute_quality_score(df)
    print(f"\n📊 BEFORE Cleaning — Quality Score: {before_score}/100")
    for metric, val in before_details.items():
        print(f"   • {metric}: {val}%")

    # ─── Step 1: Remove Duplicates ──────────────────────────────
    print("\n🔧 Step 1: Removing duplicate records...")
    dups = df.duplicated().sum()
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"   ✓ Removed {dups} duplicate rows")
    print(f"   • Rows remaining: {len(df)}")

    # ─── Step 2: Handle Missing Values ──────────────────────────
    print("\n🔧 Step 2: Handling missing values...")
    missing_before = df.isnull().sum()
    print(f"   Missing values detected:")
    for col in missing_before[missing_before > 0].index:
        print(f"     • {col}: {missing_before[col]}")

    # Fill Region from State mapping
    if "Region" in df.columns and "State" in df.columns:
        mask_region = df["Region"].isnull() & df["State"].notna()
        df.loc[mask_region, "Region"] = df.loc[mask_region, "State"].map(STATE_REGION_MAP)

    # Fill City from State mapping (use state capital as default)
    if "City" in df.columns and "State" in df.columns:
        mask_city = df["City"].isnull() & df["State"].notna()
        df.loc[mask_city, "City"] = df.loc[mask_city, "State"].map(STATE_CITY_MAP)

    # Fill Customer_Name with "Unknown"
    if "Customer_Name" in df.columns:
        df["Customer_Name"] = df["Customer_Name"].fillna("Unknown")

    # Fill any remaining missing Region/City with mode
    for col in ["Region", "City"]:
        if col in df.columns and df[col].isnull().any():
            df[col] = df[col].fillna(df[col].mode()[0])

    missing_after = df.isnull().sum().sum()
    print(f"   ✓ Resolved missing values. Remaining: {missing_after}")

    # ─── Step 3: Standardize Dates ──────────────────────────────
    print("\n🔧 Step 3: Standardizing date formats...")
    # Try multiple date formats
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], format='mixed',
                                       dayfirst=True, errors="coerce")
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"], format='mixed',
                                      dayfirst=True, errors="coerce")

    # Drop rows where dates couldn't be parsed
    date_nulls = df[["Order_Date", "Ship_Date"]].isnull().any(axis=1).sum()
    df = df.dropna(subset=["Order_Date", "Ship_Date"]).reset_index(drop=True)
    print(f"   ✓ Standardized all dates to datetime format")
    print(f"   • Dropped {date_nulls} rows with unparseable dates")

    # ─── Step 4: Remove Invalid Records ─────────────────────────
    print("\n🔧 Step 4: Removing invalid records...")

    # Convert Quantity to numeric
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    # Remove negative quantities
    neg_qty = (df["Quantity"] < 0).sum()
    df = df[df["Quantity"] > 0].reset_index(drop=True)
    print(f"   ✓ Removed {neg_qty} records with negative quantities")

    # Remove extreme outlier prices (> 5x the category median)
    outlier_count = 0
    for category in df["Category"].unique():
        cat_mask = df["Category"] == category
        median_price = df.loc[cat_mask, "Unit_Price"].median()
        outlier_mask = cat_mask & (df["Unit_Price"] > median_price * 5)
        outlier_count += outlier_mask.sum()
        df = df[~outlier_mask]
    df = df.reset_index(drop=True)
    print(f"   ✓ Removed {outlier_count} records with outlier prices")

    # ─── Step 5: Enforce Data Types ─────────────────────────────
    print("\n🔧 Step 5: Enforcing data types...")
    df["Quantity"] = df["Quantity"].astype(int)
    df["Unit_Price"] = df["Unit_Price"].astype(float).round(2)
    df["Cost_Price"] = df["Cost_Price"].astype(float).round(2)
    df["Discount"] = df["Discount"].astype(float).round(2)
    print("   ✓ All columns have correct data types")

    # ─── Step 6: Recalculate Derived Columns ────────────────────
    print("\n🔧 Step 6: Recalculating derived columns...")
    df["Sales"] = (df["Unit_Price"] * df["Quantity"] * (1 - df["Discount"])).round(2)
    df["Profit"] = (df["Sales"] - (df["Cost_Price"] * df["Quantity"])).round(2)
    df["Profit_Margin"] = ((df["Profit"] / df["Sales"]) * 100).round(2)
    df.loc[df["Sales"] == 0, "Profit_Margin"] = 0
    print("   ✓ Recalculated Sales, Profit, and Profit_Margin")

    # ─── Step 7: Add Useful Columns ─────────────────────────────
    print("\n🔧 Step 7: Adding derived date columns...")
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.month
    df["Quarter"] = df["Order_Date"].dt.quarter
    df["Day_of_Week"] = df["Order_Date"].dt.day_name()
    df["Ship_Days"] = (df["Ship_Date"] - df["Order_Date"]).dt.days
    print("   ✓ Added Year, Month, Quarter, Day_of_Week, Ship_Days")

    # ─── After Quality Score ────────────────────────────────────
    after_score, after_details = compute_quality_score(df)
    improvement = after_score - before_score
    improvement_pct = (improvement / before_score) * 100

    print(f"\n📊 AFTER Cleaning — Quality Score: {after_score}/100")
    for metric, val in after_details.items():
        print(f"   • {metric}: {val}%")

    print(f"\n🎯 Quality Improvement: {before_score} → {after_score} "
          f"(+{improvement:.2f} points, {improvement_pct:.1f}% improvement)")

    # ─── Summary ────────────────────────────────────────────────
    print(f"\n{'─' * 65}")
    print(f"  CLEANING SUMMARY")
    print(f"{'─' * 65}")
    print(f"  Rows: {initial_rows} → {len(df)} "
          f"({initial_rows - len(df)} removed)")
    print(f"  Columns: {len(df.columns)} (5 new derived columns added)")
    print(f"  Missing values: {missing_before.sum()} → {df.isnull().sum().sum()}")
    print(f"  Duplicates removed: {dups}")
    print(f"  Invalid records removed: {neg_qty + outlier_count}")
    print(f"  Quality improvement: ~{improvement_pct:.0f}%")

    # ─── Save Cleaned Data ──────────────────────────────────────
    os.makedirs(CLEAN_DIR, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    print(f"\n💾 Cleaned dataset saved: {CLEAN_PATH}")
    print(f"   • {len(df)} rows × {len(df.columns)} columns")

    print("\n" + "=" * 65)
    print("  ✅ Data cleaning complete!")
    print("=" * 65)


if __name__ == "__main__":
    main()
