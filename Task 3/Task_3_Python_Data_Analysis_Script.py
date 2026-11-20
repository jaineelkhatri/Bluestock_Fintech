"""
================================================================================
BLUESTOCK INTERNSHIP - DATA ANALYTICS PROGRAM: WEEK 1
STANDALONE PYTHON SCRIPT FOR DATA ANALYSIS & EDA
================================================================================
Usage:
    python data_analysis.py

This script:
1. Loads and audits the retail sales dataset.
2. Cleans anomalies and resolves customer-level demographic consistency.
3. Computes statistical measures (Mean, Median, Mode, Std Dev, IQR, Skewness, Kurtosis).
4. Evaluates Pearson correlation and fits a Linear Regression model.
5. Calculates Core Business KPIs (Revenue, AOV, Basket Penetration, Category Breakdown).
6. Exports cleaned data and prints a structured executive summary.
================================================================================
"""

import os
import pandas as pd
import numpy as np
from scipy import stats

def run_full_analysis():
    print("=" * 80)
    print("BLUESTOCK RETAIL SALES DATA ANALYSIS & EDA ENGINE")
    print("=" * 80)

    # 1. Load Data
    raw_file = 'Retail_Sales_Data.csv'
    if not os.path.exists(raw_file):
        raise FileNotFoundError(f"Missing '{raw_file}' in working directory.")

    df_raw = pd.read_csv(raw_file)
    print(f"\n[1] DATASET INGESTION: Loaded {len(df_raw)} records across {df_raw.shape[1]} columns.")

    # 2. Data Validation & Anomaly Checks
    null_counts = df_raw.isnull().sum().sum()
    duplicate_tx = df_raw.duplicated(subset=['Transaction_ID']).sum()
    unique_custs = df_raw['Customer_ID'].nunique()
    
    print(f"    - Null / Missing values: {null_counts}")
    print(f"    - Duplicate Transaction IDs: {duplicate_tx}")
    print(f"    - Total Unique Customers: {unique_custs}")

    # 3. Data Cleaning & Feature Engineering
    df = df_raw.copy()
    df['Price_Per_Item'] = (df['Sales'] / df['Items_in_basket']).round(2)

    # Resolve Customer Demographics (Modal gender, Median age)
    modal_gender = df.groupby('Customer_ID')['Gender'].agg(lambda x: x.mode()[0]).to_dict()
    median_age = df.groupby('Customer_ID')['Age'].agg(lambda x: int(x.median())).to_dict()
    df['Customer_Resolved_Gender'] = df['Customer_ID'].map(modal_gender)
    df['Customer_Resolved_Age'] = df['Customer_ID'].map(median_age)

    # Age Segmentation
    def segment_age(age):
        if age < 25: return 'Youth (<25)'
        elif age <= 40: return 'Young Adult (25-40)'
        elif age <= 60: return 'Middle Age (41-60)'
        else: return 'Senior (61+)'
    df['Age_Group'] = df['Age'].apply(segment_age)

    # Basket Segmentation
    def segment_basket(items):
        if items <= 3: return 'Small (2-3)'
        elif items <= 6: return 'Medium (4-6)'
        else: return 'Bulk / Large (7+)'
    df['Basket_Segment'] = df['Items_in_basket'].apply(segment_basket)

    # IQR Outlier Detection
    q1_s, q3_s = df['Sales'].quantile(0.25), df['Sales'].quantile(0.75)
    iqr_s = q3_s - q1_s
    upper_s = q3_s + 1.5 * iqr_s
    lower_s = max(0, q1_s - 1.5 * iqr_s)

    q1_b, q3_b = df['Items_in_basket'].quantile(0.25), df['Items_in_basket'].quantile(0.75)
    iqr_b = q3_b - q1_b
    upper_b = q3_b + 1.5 * iqr_b

    df['Is_Outlier'] = (df['Sales'] > upper_s) | (df['Items_in_basket'] > upper_b)
    outlier_count = df['Is_Outlier'].sum()

    print(f"\n[2] DATA CLEANING & STATISTICAL OUTLIER DETECTION:")
    print(f"    - Sales IQR: ${iqr_s:.2f} | Outlier Threshold: > ${upper_s:.2f}")
    print(f"    - Basket IQR: {iqr_b:.1f} | Outlier Threshold: > {upper_b:.1f} items")
    print(f"    - Outlier Transactions: {outlier_count} ({outlier_count / len(df) * 100:.2f}%)")

    # Save cleaned dataset
    clean_file = 'Cleaned_Retail_Sales_Data.csv'
    df.to_csv(clean_file, index=False)
    print(f"    - Cleaned dataset saved to '{clean_file}'.")

    # 4. Descriptive Statistics
    sales = df['Sales']
    basket = df['Items_in_basket']
    age = df['Age']

    print("\n[3] DESCRIPTIVE & INFERENTIAL STATISTICS:")
    stats_df = pd.DataFrame({
        "Variable": ["Sales ($)", "Basket Size (units)", "Customer Age (years)"],
        "Mean": [sales.mean(), basket.mean(), age.mean()],
        "Median": [sales.median(), basket.median(), age.median()],
        "Mode": [sales.mode()[0], basket.mode()[0], age.mode()[0]],
        "Std Dev": [sales.std(), basket.std(), age.std()],
        "Variance": [sales.var(), basket.var(), age.var()],
        "Skewness": [sales.skew(), basket.skew(), age.skew()],
        "Kurtosis": [sales.kurtosis(), basket.kurtosis(), age.kurtosis()]
    })
    print(stats_df.round(2).to_string(index=False))

    # Pearson Correlation
    print("\n[4] PEARSON CORRELATION MATRIX:")
    corr = df[['Sales', 'Items_in_basket', 'Age', 'Price_Per_Item']].corr()
    print(corr.round(4).to_string())

    # Linear Regression Model
    slope, intercept, r_val, p_val, std_err = stats.linregress(basket, sales)
    print(f"\n[5] LINEAR REGRESSION MODEL: Sales = Beta0 + Beta1 * (Items_in_basket)")
    print(f"    - Intercept (Beta 0): {intercept:.2f}")
    print(f"    - Slope (Beta 1):     {slope:.2f}")
    print(f"    - Correlation (r):   {r_val:.4f}")
    print(f"    - R-Squared (R²):     {r_val**2:.4f}")
    print(f"    - p-value:           {p_val:.4e} (Significant: {p_val < 0.05})")

    # 5. Core Business KPIs
    total_rev = sales.sum()
    total_tx = len(df)
    total_items = basket.sum()
    aov = sales.mean()

    print("\n[6] CORE BUSINESS KPIS:")
    print(f"    - Total Gross Revenue:       ${total_rev:,.2f}")
    print(f"    - Total Transactions:        {total_tx:,}")
    print(f"    - Total Units Sold:          {total_items:,}")
    print(f"    - Average Order Value (AOV): ${aov:,.2f}")
    print(f"    - Average Basket Size:       {basket.mean():.2f} items")

    print("\n[7] CATEGORY PERFORMANCE:")
    cat_summary = df.groupby('Shop_Category').agg(
        Orders=('Transaction_ID', 'count'),
        Revenue=('Sales', 'sum'),
        AOV=('Sales', 'mean'),
        Units=('Items_in_basket', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    cat_summary['Rev_Share_%'] = (cat_summary['Revenue'] / total_rev * 100).round(2)
    cat_summary['Revenue'] = cat_summary['Revenue'].apply(lambda x: f"${x:,.2f}")
    cat_summary['AOV'] = cat_summary['AOV'].apply(lambda x: f"${x:,.2f}")
    print(cat_summary.to_string(index=False))

    print("\n[8] STATE GEOGRAPHIC PERFORMANCE:")
    state_summary = df.groupby('State').agg(
        Orders=('Transaction_ID', 'count'),
        Revenue=('Sales', 'sum'),
        AOV=('Sales', 'mean')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    state_summary['Rev_Share_%'] = (state_summary['Revenue'] / total_rev * 100).round(2)
    state_summary['Revenue'] = state_summary['Revenue'].apply(lambda x: f"${x:,.2f}")
    state_summary['AOV'] = state_summary['AOV'].apply(lambda x: f"${x:,.2f}")
    print(state_summary.to_string(index=False))

    print("\n" + "=" * 80)
    print("ANALYSIS EXECUTION COMPLETE - ALL DELIVERABLES SYNCHRONIZED")
    print("=" * 80)

if __name__ == '__main__':
    run_full_analysis()
