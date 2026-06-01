# Power BI Dashboard Implementation Guide

This guide provides step-by-step instructions for building the interactive **Sales Performance & Revenue Analysis Dashboard** using Power BI Desktop, based on the cleaned dataset.

## 1. Data Import
1. Open **Power BI Desktop**.
2. Click **Get Data** -> **Text/CSV**.
3. Select `data/cleaned/sales_cleaned.csv`.
4. Click **Transform Data** to open Power Query Editor just to verify data types (everything should be correct since we cleaned it in Python).
5. Click **Close & Apply**.

## 2. DAX Measures (KPIs)
Right-click on your `sales_cleaned` table and select **New Measure** to create the following KPIs:

### Total Revenue
```dax
Total Revenue = SUM(sales_cleaned[Sales])
```

### Total Profit
```dax
Total Profit = SUM(sales_cleaned[Profit])
```

### Profit Margin
```dax
Profit Margin = DIVIDE([Total Profit], [Total Revenue], 0)
```
*(Format this measure as a Percentage %)*

### Total Orders
```dax
Total Orders = DISTINCTCOUNT(sales_cleaned[Order_ID])
```

### YoY Growth (Revenue)
First, you need a Date table or rely on the built-in date hierarchy. Assuming built-in:
```dax
Previous Year Revenue = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(sales_cleaned[Order_Date]))
```
```dax
YoY Growth = DIVIDE([Total Revenue] - [Previous Year Revenue], [Previous Year Revenue], 0)
```
*(Format this measure as a Percentage %)*

## 3. Dashboard Layout & Visuals (Beginner Step-by-Step)

We will build the dashboard in three rows: Top (KPIs), Middle (Charts), and Bottom (Details).

### Top Row: KPI Cards
A "Card" is a visual that displays a single number. We need 4 of them.

1. **Total Revenue Card**:
   - In the **Visualizations pane** (on the right), click the **Card** icon (it looks like a rectangle with "123" inside).
   - In the **Data pane** (far right), check the box next to your new `Total Revenue` measure.
   - Resize the card and place it in the top left corner of your blank canvas.
2. **Total Profit Card**:
   - Click anywhere on the blank white canvas (to deselect the first card).
   - Click the **Card** icon again.
   - Check the box for `Total Profit`. Place this next to the first card.
3. **Repeat** this process to create two more cards for `Profit Margin` and `YoY Growth`. 
   - *Tip: Arrange them in a neat row across the top.*

### Middle Row: Trends & Categories

1. **Line Chart (Revenue Trend)**:
   - Click the blank canvas, then click the **Line chart** icon in the Visualizations pane.
   - Drag the `Order_Date` field from the Data pane into the **X-axis** box (under the Visualizations pane).
   - Drag the `Total Revenue` measure into the **Y-axis** box.
   - Resize it to take up the left half of the middle section.
   
2. **Donut Chart (Revenue by Category)**:
   - Click the blank canvas, then click the **Donut chart** icon (looks like a hollow pie chart).
   - Drag `Category` into the **Legend** box.
   - Drag `Total Revenue` into the **Values** box.
   - Place this next to your Line Chart on the right. *Notice how the "Technology" slice is the biggest (around 40%)!*

### Bottom Row: Drill-downs & Geography

1. **Matrix / Table (Top Products)**:
   - Click the blank canvas, then click the **Matrix** icon (looks like a blue spreadsheet).
   - Drag `Product_Name` into the **Rows** box.
   - Drag `Total Revenue`, `Total Profit`, and `Profit Margin` into the **Values** box.
   - Click the three dots (...) at the top right of this visual, select **Sort by**, and choose `Total Revenue` to show the best sellers at the top.
   
2. **Map (Regional Performance)**:
   - Click the blank canvas, then click the **Map** icon (looks like a small globe).
   - Drag `State` into the **Location** box.
   - Drag `Total Revenue` into the **Bubble size** box.
   - Drag `Total Profit` into the **Tooltips** box (so you see profit when you hover over a bubble).

## 4. Interactive Slicers (Filters)

Slicers are interactive menus that let the user filter the whole dashboard.

1. **Year Filter**:
   - Click the blank canvas, then click the **Slicer** icon (looks like a table with a funnel).
   - Drag `Order_Date` into the **Field** box.
   - *Tip: Go to the "Format your visual" tab (the paintbrush icon), click "Slicer settings", and change the style to "Dropdown" to save space.*
2. **Region Filter**:
   - Click the blank canvas, add another **Slicer**, and drag `Region` into the Field box.
3. **Segment Filter**:
   - Add a third **Slicer** and drag `Segment` into the Field box.
   
*Now, if you click "Consumer" in your Segment slicer, all the charts and cards will instantly update to show only Consumer data!*

## 5. Design Tips
- **Colors**: Use consistent colors for categories (e.g., Blue for Technology, Purple for Furniture, Orange for Office Supplies).
- **Titles**: Ensure every visual has a clear, descriptive title.
- **Tooltips**: Customize tooltips to show extra information (like Quantity sold) when hovering over charts.
