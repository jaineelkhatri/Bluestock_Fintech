# Bluestock FinTech Internship: Week 2 Master Deliverables Summary
**Internship Role:** Data Analyst Intern (FinTech Track)  
**Program:** Domain Fundamentals & Software Engineering Ecosystem  
**Author:** Data Analyst Intern (`jaineelkhatri` / `jaineelpavish`)  
**Project Start Date:** 11 Nov 2026  
**Week 2 Due Date:** 23 Nov 2026 (11:59 PM IST)  
**Status:** Completed & Ready for Mentor Review  

---

## 1. Overview & Objective Alignment

During Week 2 of the Bluestock Data Analyst Internship, the primary objective is to build deep domain literacy in Indian financial markets and understand the full-stack software architecture in which FinTech data analysts operate. This ensures that every SQL query, Python feature engineering script, Power BI KPI, and statistical model is built on solid financial grounding and architectural awareness.

All **6 mandatory deliverables** and **Daily Agile Standups** have been completed, verified, and structured into dedicated directories within this repository for submission ahead of the **23 November 2026** deadline.

---

## 2. Week 2 Deliverables Matrix

| # | Deliverable Name | Core Topics Covered | Key File / Artifact Links | Status |
| :-: | :--- | :--- | :--- | :-: |
| **1** | **Stock Market Fundamentals Document** | Primary/Secondary Markets, NSE vs BSE, Nifty 50 & Sensex, Mainboard vs SME IPOs, Market Cap tiers, Valuation Ratios (P/E, P/B, EPS, Dividend Yield), Corporate Actions (Bonus vs Split), Liquidity & Volume. | [`Week_2/Task_1_Stock_Market_Fundamentals/01_Stock_Market_Concepts_Summary.md`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_1_Stock_Market_Fundamentals/01_Stock_Market_Concepts_Summary.md) | **COMPLETE** |
| **2** | **Financial Statement Analysis** | Comprehensive multi-year analysis (FY22–FY24) of **Tata Consultancy Services (TCS - NSE: TCS)**: Consolidated Balance Sheet, P&L Statement, Cash Flow Statement, 15+ Financial Ratios (ROE: 50.7%, ROCE: 65.9%, Zero Debt, 96.6% CFO conversion). | [`Week_2/Task_1_Stock_Market_Fundamentals/02_Financial_Statement_Analysis_TCS.md`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_1_Stock_Market_Fundamentals/02_Financial_Statement_Analysis_TCS.md) & [`TCS_Financial_Model_and_Ratios.csv`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_1_Stock_Market_Fundamentals/TCS_Financial_Model_and_Ratios.csv) | **COMPLETE** |
| **3** | **REST API & JSON Data Extraction** | HTTP Methods (GET, POST), Status Codes, JSON parsing, API Keys/JWT Auth, Query Params. Automated Python ETL pipeline fetching live exchange rates, computing INR crosses, and saving clean CSV. Includes Postman collection. | [`Week_2/Task_2_REST_APIs_and_JSON/api_data_extractor.py`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/api_data_extractor.py), [`financial_market_data.csv`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/financial_market_data.csv), [`raw_market_data.json`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/raw_market_data.json), [`API_Data_Extraction_Assignment.ipynb`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/API_Data_Extraction_Assignment.ipynb) & [`bluestock_fintech_api_collection.json`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/bluestock_fintech_api_collection.json) | **COMPLETE** |
| **4** | **Software Architecture Diagram & Spec** | Frontend vs Backend, Client-Server, REST vs WebSockets, PostgreSQL OLTP, Debezium CDC, Apache Kafka, Airflow ETL, Snowflake/ClickHouse OLAP, and Power BI BI layer. High-res diagram & interactive HTML tool. | [`Week_2/Task_4_Software_Architecture/Software_Architecture_and_Data_Flow.md`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_4_Software_Architecture/Software_Architecture_and_Data_Flow.md), [`architecture_diagram.png`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_4_Software_Architecture/architecture_diagram.png) & [`interactive_architecture_diagram.html`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_4_Software_Architecture/interactive_architecture_diagram.html) | **COMPLETE** |
| **5** | **FinTech Ecosystem & Research Report** | Discount vs Full-Service Brokers, Demat/Trading/Bank 3-in-1, Depositories (NSDL & CDSL), SEBI mandates, T+1 rolling settlement lifecycle, market participants. In-depth case study on **Zerodha**: Behavioral Nudge engine, real-time SPAN/VaR RMS, and Console portfolio attribution. | [`Week_2/Task_5_FinTech_Research_Report/FinTech_Platform_Research_Report_Zerodha.md`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_5_FinTech_Research_Report/FinTech_Platform_Research_Report_Zerodha.md) | **COMPLETE** |
| **6** | **Git & GitHub Repository Versioning** | Git VCS commands, feature branching, Pull Request workflows, `.gitignore` configuration, atomic commit history, and GitHub upload helper script. | [`Week_2/Task_3_Git_and_GitHub/Git_and_GitHub_Mastery_Guide.md`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_3_Git_and_GitHub/Git_and_GitHub_Mastery_Guide.md) & [`git_setup_commands.bat`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_3_Git_and_GitHub/git_setup_commands.bat) | **COMPLETE** |

---

## 3. Directory Structure

```
Week_2/
│
├── Week_2_Daily_Standup_Reports.md           <- Daily Agile standup logs (17-23 Nov) & Slack templates
│
├── 📁 Task_1_Stock_Market_Fundamentals/
│   ├── 01_Stock_Market_Concepts_Summary.md       <- Concise master guide on Indian equities, exchanges & ratios
│   ├── 02_Financial_Statement_Analysis_TCS.md    <- In-depth 3-year audit analysis of Tata Consultancy Services
│   └── TCS_Financial_Model_and_Ratios.csv        <- Tabular dataset of financial statements & calculated ratios
│
├── 📁 Task_2_REST_APIs_and_JSON/
│   ├── api_data_extractor.py                     <- Standalone CLI pipeline fetching REST data & generating CSV
│   ├── API_Data_Extraction_Assignment.ipynb      <- Interactive Jupyter Notebook with analysis & visualizations
│   ├── raw_market_data.json                      <- Raw API JSON response payload (166 currency pairs)
│   ├── financial_market_data.csv                 <- Cleaned, transformed dataset with INR cross rates
│   ├── bluestock_fintech_api_collection.json     <- Postman & Bruno v2.1.0 importable collection
│   ├── API_Data_Extraction_Documentation.md      <- In-depth HTTP, JSON & API testing guide
│   └── generate_notebook.py                      <- Notebook generator script
│
├── 📁 Task_3_Git_and_GitHub/
│   ├── Git_and_GitHub_Mastery_Guide.md           <- Complete VCS workflows, commands, and PR protocols
│   └── git_setup_commands.bat                    <- One-click Windows script to push repository to GitHub
│
├── 📁 Task_4_Software_Architecture/
│   ├── Software_Architecture_and_Data_Flow.md    <- Architectural specification of client-to-BI data pipeline
│   ├── architecture_diagram.png                  <- 300 DPI high-resolution architecture diagram
│   ├── interactive_architecture_diagram.html     <- Interactive web app to explore architectural components
│   └── generate_architecture_diagram.py          <- Diagram generator script
│
├── 📁 Task_5_FinTech_Research_Report/
│   └── FinTech_Platform_Research_Report_Zerodha.md <- Indian capital market infrastructure & Zerodha analytics case study
│
└── Week_2_Master_Executive_Summary.md            <- Master Week 2 summary document (This file)
```

---

## 4. Mentor Evaluation Ready

All deliverables are self-contained, rigorously verified, and ready for evaluation through discussions, technical quizzes, or code inspection.
