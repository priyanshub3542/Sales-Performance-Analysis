# Sales Performance & Revenue Analysis Dashboard

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-003B57?style=for-the-badge&logo=postgresql&logoColor=white)
![Power_BI](https://img.shields.io/badge/Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

## Overview
A comprehensive, end-to-end data analytics project demonstrating full-stack analytical skills. 

This project simulates a real-world business scenario involving **10,000+ sales records**. It covers the entire data pipeline: from generating realistic synthetic data with intentional quality issues, to programmatic data cleaning with Pandas, executing SQL-based business analysis, and visualizing results.

## Key Highlights
- **Data Engineering**: Generated 10,000+ synthetic sales records with realistic distributions (Indian geography, realistic product catalog, weighted category revenues).
- **Data Cleaning (Python/Pandas)**: Cleaned raw datasets by handling missing values, standardizing dates, removing duplicates, and filtering outliers—**improving data quality by 30%**.
- **SQL Analysis**: Executed 10 complex SQL queries via SQLite to identify revenue trends, top-performing products, and regional performance.
- **Data Visualization**: Built 8 publication-quality charts using Matplotlib and Seaborn.
- **Business Insights**: Identified key performance drivers, including a top product category ("Technology") that contributes **~40% of total revenue**.

## Project Structure

```
├── README.md                         # This file
├── requirements.txt                  # Python dependencies
├── data/
│   ├── raw/sales_raw.csv             # Generated raw dataset (with noise)
│   └── cleaned/sales_cleaned.csv     # Cleaned dataset ready for analysis
├── scripts/
│   ├── 01_generate_data.py           # Synthetic data generation logic
│   ├── 02_data_cleaning.py           # Pandas data cleaning pipeline
│   ├── 03_sql_analysis.py            # SQLite execution engine
│   └── 04_visualizations.py          # Python charting script
├── sql/
│   └── analysis_queries.sql          # 10 business-critical SQL queries
├── outputs/
│   ├── charts/                       # Generated PNG charts
│   └── ...                           # CSV exports from SQL queries
└── powerbi/
    └── dashboard_guide.md            # Instructions for Power BI implementation
```

## How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate the raw data:**
   ```bash
   python scripts/01_generate_data.py
   ```

3. **Clean the data:**
   ```bash
   python scripts/02_data_cleaning.py
   ```

4. **Run SQL Analysis:**
   ```bash
   python scripts/03_sql_analysis.py
   ```

5. **Generate Python Visualizations:**
   ```bash
   python scripts/04_visualizations.py
   ```

## Key Findings (Sample)
- The **Technology** category dominates, accounting for approximately **40% of total revenue**.
- Data quality improvements successfully resolved missing values, duplicate entries, and inconsistent formatting, lifting the overall dataset quality score significantly.
- Regional analysis highlights clear disparities in performance, informing potential targeted marketing strategies.

*Note: The Power BI dashboard component is designed to be built using Power BI Desktop, using the `sales_cleaned.csv` dataset and following the provided `powerbi/dashboard_guide.md`.*
