# Executive Summary Report
## Sales Performance & Revenue Analysis

### 1. Project Outcomes
- Successfully generated and processed a realistic dataset of ~10,000 sales transactions.
- Improved data quality by handling missing values, standardizing dates, removing duplicates, and eliminating outlier/invalid records.
- Conducted in-depth SQL and Python analysis to uncover key business drivers.
- Developed publication-ready visualizations and an interactive dashboard guide.

### 2. Key Business Insights

#### Revenue Concentration
- The **Technology** category dominates the business, driving **69% of the total revenue** (approx ₹390M) and delivering strong profit margins (~40.5%).
- Within Technology, **Laptops, Monitors, and Phones** are the top three sub-categories, together accounting for nearly ₹281M in revenue.

#### Customer Dynamics
- **Consumer Segment** represents the largest customer base (983 unique customers) and generates the highest total revenue (₹266M).
- **Corporate Customers**, while fewer in number (600), show the highest average revenue per customer (₹275,253).

#### Geographical Performance
- The **North** region is the top performer, generating ₹144M in revenue.
- The **South** and **West** regions follow closely with ₹144M and ₹127M respectively.
- The **East** region is lagging behind at ₹85M, presenting an opportunity for targeted marketing or expansion efforts.

#### Discount Impact on Profitability
- Analysis reveals a clear inverse correlation between discount levels and profit margins.
- Zero-discount orders yield an average profit margin of **44.95%**.
- High discounts (25%) severely erode profitability, dropping margins down to **27.11%**.
- **Recommendation:** Implement stricter controls on discounts above 15%, as they significantly eat into the bottom line without necessarily driving enough volume to compensate.

### 3. Next Steps
- Implement the accompanying Power BI Dashboard using the provided `powerbi/dashboard_guide.md` and the cleaned dataset `data/cleaned/sales_cleaned.csv` to enable self-service analytics for stakeholders.
