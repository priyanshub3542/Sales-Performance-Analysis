-- ═══════════════════════════════════════════════════════════════
-- SALES PERFORMANCE & REVENUE ANALYSIS — SQL QUERIES
-- ═══════════════════════════════════════════════════════════════
-- Database: SQLite (in-memory)
-- Dataset:  sales_cleaned.csv loaded into table 'sales'
-- ═══════════════════════════════════════════════════════════════


-- ───────────────────────────────────────────────────────────────
-- QUERY 1: Overall KPIs — Total Revenue, Total Profit, Profit Margin
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: High-level business health check
SELECT 
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Overall_Profit_Margin,
    COUNT(DISTINCT Order_ID) AS Total_Orders,
    COUNT(DISTINCT Customer_ID) AS Total_Customers
FROM sales;


-- ───────────────────────────────────────────────────────────────
-- QUERY 2: Revenue by Year with Year-over-Year (YoY) Growth
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Track annual growth trajectory
SELECT 
    Year,
    printf('₹%,.2f', SUM(Sales)) AS Annual_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Annual_Profit,
    COUNT(*) AS Order_Count,
    printf('%.2f%%', 
        CASE 
            WHEN LAG(SUM(Sales)) OVER (ORDER BY Year) IS NOT NULL 
            THEN ((SUM(Sales) - LAG(SUM(Sales)) OVER (ORDER BY Year)) * 100.0 
                  / LAG(SUM(Sales)) OVER (ORDER BY Year))
            ELSE NULL 
        END
    ) AS YoY_Growth
FROM sales
GROUP BY Year
ORDER BY Year;


-- ───────────────────────────────────────────────────────────────
-- QUERY 3: Top 10 Products by Revenue
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Identify best-selling products
SELECT 
    Product_Name,
    Category,
    Sub_Category,
    COUNT(*) AS Times_Sold,
    SUM(Quantity) AS Units_Sold,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Profit_Margin
FROM sales
GROUP BY Product_Name
ORDER BY SUM(Sales) DESC
LIMIT 10;


-- ───────────────────────────────────────────────────────────────
-- QUERY 4: Revenue by Category — Proving Technology ~40%
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Category-level performance breakdown
SELECT 
    Category,
    COUNT(*) AS Order_Count,
    SUM(Quantity) AS Units_Sold,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Profit_Margin,
    printf('%.1f%%', (SUM(Sales) * 100.0 / (SELECT SUM(Sales) FROM sales))) AS Revenue_Share
FROM sales
GROUP BY Category
ORDER BY SUM(Sales) DESC;


-- ───────────────────────────────────────────────────────────────
-- QUERY 5: Regional Performance
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Geographic revenue and profitability analysis
SELECT 
    Region,
    COUNT(DISTINCT State) AS States,
    COUNT(DISTINCT City) AS Cities,
    COUNT(*) AS Order_Count,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Profit_Margin,
    printf('₹%,.2f', AVG(Sales)) AS Avg_Order_Value
FROM sales
GROUP BY Region
ORDER BY SUM(Sales) DESC;


-- ───────────────────────────────────────────────────────────────
-- QUERY 6: Monthly Revenue Trends
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Identify seasonality patterns
SELECT 
    Month,
    CASE Month
        WHEN 1 THEN 'January'   WHEN 2 THEN 'February'
        WHEN 3 THEN 'March'     WHEN 4 THEN 'April'
        WHEN 5 THEN 'May'       WHEN 6 THEN 'June'
        WHEN 7 THEN 'July'      WHEN 8 THEN 'August'
        WHEN 9 THEN 'September' WHEN 10 THEN 'October'
        WHEN 11 THEN 'November' WHEN 12 THEN 'December'
    END AS Month_Name,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', AVG(Sales)) AS Avg_Order_Value,
    COUNT(*) AS Order_Count
FROM sales
GROUP BY Month
ORDER BY Month;


-- ───────────────────────────────────────────────────────────────
-- QUERY 7: Customer Segment Analysis
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Understand which customer segments drive revenue
SELECT 
    Segment,
    COUNT(DISTINCT Customer_ID) AS Unique_Customers,
    COUNT(*) AS Total_Orders,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Profit_Margin,
    printf('₹%,.2f', SUM(Sales) * 1.0 / COUNT(DISTINCT Customer_ID)) AS Revenue_Per_Customer
FROM sales
GROUP BY Segment
ORDER BY SUM(Sales) DESC;


-- ───────────────────────────────────────────────────────────────
-- QUERY 8: Top 10 Customers by Revenue
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Identify high-value customers
SELECT 
    Customer_ID,
    Customer_Name,
    Segment,
    Region,
    COUNT(*) AS Total_Orders,
    SUM(Quantity) AS Total_Units,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit
FROM sales
GROUP BY Customer_ID
ORDER BY SUM(Sales) DESC
LIMIT 10;


-- ───────────────────────────────────────────────────────────────
-- QUERY 9: Discount Impact Analysis
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Understand how discounts affect profitability
SELECT 
    printf('%.0f%%', Discount * 100) AS Discount_Level,
    COUNT(*) AS Order_Count,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Avg_Profit_Margin,
    printf('₹%,.2f', AVG(Sales)) AS Avg_Order_Value
FROM sales
GROUP BY Discount
ORDER BY Discount;


-- ───────────────────────────────────────────────────────────────
-- QUERY 10: Sub-Category Performance Ranking
-- ───────────────────────────────────────────────────────────────
-- PURPOSE: Detailed product category breakdown
SELECT 
    Category,
    Sub_Category,
    COUNT(*) AS Order_Count,
    SUM(Quantity) AS Units_Sold,
    printf('₹%,.2f', SUM(Sales)) AS Total_Revenue,
    printf('₹%,.2f', SUM(Profit)) AS Total_Profit,
    printf('%.2f%%', (SUM(Profit) * 100.0 / SUM(Sales))) AS Profit_Margin,
    RANK() OVER (ORDER BY SUM(Sales) DESC) AS Revenue_Rank
FROM sales
GROUP BY Category, Sub_Category
ORDER BY SUM(Sales) DESC;
