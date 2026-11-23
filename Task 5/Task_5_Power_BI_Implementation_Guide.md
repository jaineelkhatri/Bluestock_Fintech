# Power BI Business Performance Dashboard - Implementation Guide
**Bluestock Internship - Data Analytics Program: Week 1**  
**Dataset:** `Cleaned_Retail_Sales_Data.csv`  
**Target Application:** Power BI Desktop / Power BI Service  

---

## 1. Overview & Architecture

This guide provides step-by-step instructions for constructing an enterprise-grade **Business Performance Dashboard** in Power BI Desktop using `Cleaned_Retail_Sales_Data.csv`.

### Key Features of the Dashboard:
- **Star-Schema Dimensional Model:** Separating transaction events from customer and product dimensions for optimal compression and DAX performance.
- **Centralized DAX Measure Table:** 22+ reusable DAX formulas for dynamic KPI calculation, margin estimation, and ranking.
- **Multi-Page Executive Layout:**
  - **Page 1: Executive Overview & Macro KPIs** (High-level health, top metrics, geographic revenue, gender split).
  - **Page 2: Product & Category Deep-Dive** (Category revenue, unit sales, gross profit margin, price vs volume).
  - **Page 3: Customer Intelligence & Regional Demographics** (Age cohort spend, VIP customer concentration, basket size segmentation).
- **Interactive Slicers:** Universal cross-filtering across State, Shop Category, Gender, and Age Bracket.

---

## 2. Data Loading & Power Query (ETL) Instructions

1. **Launch Power BI Desktop** -> Click **Get Data** -> Select **Text/CSV**.
2. Browse to and select `Cleaned_Retail_Sales_Data.csv`.
3. In the preview window, select **Transform Data** to open the **Power Query Editor**.
4. **Data Type Verification:**
   - `Transaction_ID` -> Whole Number (`Int64.Type`)
   - `Customer_ID` -> Whole Number (`Int64.Type`)
   - `State` -> Text
   - `Age` -> Whole Number
   - `Shop_Category` -> Text
   - `Sales` -> Fixed Decimal Number / Currency (`Currency.Type`)
   - `Gender` -> Text
   - `Items_in_basket` -> Whole Number
   - `Price_Per_Item` -> Decimal Number (`type number`)
   - `Age_Group` -> Text
   - `Basket_Segment` -> Text
   - `Is_Outlier` -> True/False (`type logical`)
5. **Rename the Query** to `Fact_Transactions`.
6. Click **Close & Apply** to load into the data model.

---

## 3. Data Modeling (Star Schema Setup)

In Power BI's **Model View**, construct a clean dimensional model:

```
                  +---------------------------+
                  |      Dim_Categories       |
                  +---------------------------+
                  | Category_Name (PK)        |
                  | Target_Margin_Pct         |
                  +-------------+-------------+
                                | 1
                                |
                                | *
+---------------------------+   |   +---------------------------+
|       Dim_Customers       |   |   |       Dim_Geography       |
+---------------------------+   |   +---------------------------+
| Customer_ID (PK)          |   |   | State (PK)                |
| Resolved_Gender           |   |   | Region_Name               |
| Resolved_Age              |   |   +-------------+-------------+
| Age_Group                 |   |                 | 1
+-------------+-------------+   |                 |
              | 1               |                 | *
              |                 |                 |
              | *               v *               |
+-------------+-----------------+-----------------+-------------+
|                     Fact_Transactions                         |
+---------------------------------------------------------------+
| Transaction_ID (PK)                                           |
| Customer_ID (FK -> Dim_Customers)                             |
| State (FK -> Dim_Geography)                                   |
| Shop_Category (FK -> Dim_Categories)                          |
| Sales ($)                                                     |
| Items_in_basket                                               |
| Price_Per_Item                                                |
| Is_Outlier                                                    |
+---------------------------------------------------------------+
```

### Relationship Properties:
- `Dim_Customers[Customer_ID]` **1 : \*** `Fact_Transactions[Customer_ID]` (Single Cross-Filter Direction).
- `Dim_Categories[Category_Name]` **1 : \*** `Fact_Transactions[Shop_Category]` (Single Cross-Filter Direction).
- `Dim_Geography[State]` **1 : \*** `Fact_Transactions[State]` (Single Cross-Filter Direction).

---

## 4. Key DAX Measures Setup

Create a dedicated empty table named `_Measures` to house all calculated logic. All DAX scripts are stored in [`dax_measures.dax`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/dax_measures.dax).

### Core Highlights:
```dax
// Gross Revenue
Total Sales = SUM(Fact_Transactions[Sales])

// Average Order Value
Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)

// Average Basket Size
Average Basket Size = DIVIDE([Total Units Sold], [Total Orders], 0)

// Dynamic Category Rank
Category Sales Rank = 
RANKX(
    ALLSELECTED(Dim_Categories[Shop_Category]),
    [Total Sales],
    ,
    DESC,
    Dense
)
```

---

## 5. Visual Layout & Page-by-Page Design Specifications

### Canvas Theme & Color Palette:
- **Canvas Background:** `#F8FAFC` (Clean Modern Off-White)
- **Card & Visual Containers:** `#FFFFFF` with soft drop shadow (Offset 2px, Blur 8px, Transparency 85%)
- **Primary Brand Navy:** `#1A365D`
- **Secondary Slate Blue:** `#2B6CB0`
- **Teal / Accent:** `#319795`
- **Warning / Outlier Red:** `#E53E3E`

---

### Page 1: Executive Overview Dashboard
- **Top Header Bar (Height 70px):**
  - Title: **RETAIL SALES PERFORMANCE DASHBOARD**
  - Subtitle: *Bluestock Analytics | Executive Performance & KPI Center*
  - Top Right: Date slicer & State dropdown slicer.
- **Top Row (Row 1): 5 KPI Card Visuals (Height 110px each):**
  1. **Total Revenue:** Card visual displaying `[Total Sales]` formatted as `$#,##0` (e.g. `$66,446`).
  2. **Total Orders:** Card visual displaying `[Total Orders]` formatted as `#,##0` (e.g. `312`).
  3. **Average Order Value (AOV):** Card visual displaying `[Average Order Value]` formatted as `$#,##0.00` (e.g. `$212.97`).
  4. **Average Basket Size:** Card visual displaying `[Average Basket Size]` formatted as `0.0` (e.g. `4.3 items`).
  5. **Active Customers:** Card visual displaying `[Active Customers]` formatted as `#,##0` (e.g. `113`).
- **Middle Row (Row 2): Core Visuals:**
  - **Left (Width 55%): Clustered Bar Chart - Revenue by Product Category**
    - X-Axis: `Shop_Category`
    - Y-Axis: `[Total Sales]`
    - Line Axis / Secondary: `[Average Order Value]`
    - Data Labels: Enabled on bars (`$#,##0`).
  - **Right (Width 45%): Donut Chart - Revenue Share by Gender**
    - Legend: `Gender` (Female, Male)
    - Values: `[Total Sales]`
    - Detail Labels: Category & Percent of Total (Female: 63.9%, Male: 36.1%).
- **Bottom Row (Row 3): Geographic & Basket Segmentation:**
  - **Left (Width 55%): Horizontal Bar Chart - Revenue by State**
    - Y-Axis: `State` (Sorted descending by `[Total Sales]`).
    - X-Axis: `[Total Sales]`
    - Color fill: Gradient based on `[Total Sales]`.
  - **Right (Width 45%): Clustered Column Chart - Order Volume by Basket Segment**
    - X-Axis: `Basket_Segment` (Small, Medium, Bulk)
    - Y-Axis: `[Total Orders]`
    - Tooltips: `[Total Sales]`, `[Average Order Value]`.

---

### Page 2: Product & Category Intelligence
- **Visual 1 (Top Left): Matrix Table - Category Scorecard**
  - Rows: `Shop_Category`
  - Values: `[Total Orders]`, `[Total Units Sold]`, `[Total Sales]`, `[Average Order Value]`, `[Category Revenue Share Pct]`.
  - Conditional Formatting: Data bars on `Total Sales`, background color scale on `Rev Share %`.
- **Visual 2 (Top Right): Scatter Plot - Unit Price vs Total Sales**
  - X-Axis: `Price_Per_Item`
  - Y-Axis: `Sales`
  - Legend: `Shop_Category`
  - Trendline: Enabled (Visualizes strong positive $r = 0.822$ correlation).
- **Visual 3 (Bottom): Stacked Column Chart - Category Sales by State**
  - X-Axis: `State`
  - Y-Axis: `[Total Sales]`
  - Legend: `Shop_Category`
  - Illustrates category preferences across geographic territories.

---

### Page 3: Customer Demographics & Cohort Analysis
- **Visual 1 (Top Left): 100% Stacked Bar Chart - Age Group by Product Category**
  - Shows which age demographics purchase each category (e.g. Seniors buying Clothes & Grocery, Youth buying Electronics).
- **Visual 2 (Top Right): Treemap - Revenue by Customer Spending Tier**
  - Group: `Customer Tier` (VIP, Mid, Standard)
  - Values: `[Total Sales]`
  - Highlights Pareto 80/20 customer distribution.
- **Visual 3 (Bottom Table): Top 10 VIP Customer Leaderboard**
  - Columns: `Customer_ID`, `State`, `Resolved_Gender`, `Resolved_Age`, `Total Orders`, `Total Sales`, `Avg Basket Size`.
  - Ranked by `[Total Sales]` descending.

---

## 6. Testing & Interaction Validation

1. **Cross-Filtering:** Click on the "Clothes" bar in the category chart; verify that all KPI cards and the State chart dynamically recalculate to show only Apparel performance ($16,796 sales, 75 orders).
2. **State Drill-Down:** Click on "DP"; verify that category share and customer count update immediately to reflect the Delhi-NCR market ($23,346 sales, 97 orders).
3. **Outlier Filtering:** Use the slicer on `Is_Outlier` to view metrics with and without statistical extreme transactions.

---
*Guide compiled for Bluestock Internship Program.*
