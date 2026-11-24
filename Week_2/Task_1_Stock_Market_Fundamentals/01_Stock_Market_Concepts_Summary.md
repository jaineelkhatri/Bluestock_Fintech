# Stock Market Fundamentals & Market Microstructure
**Document Type:** FinTech Domain Knowledge Summary  
**Author:** Data Analyst Intern | Bluestock Fintech  
**Target Audience:** FinTech Product, Analytics & Engineering Teams  
**Date:** November 2026  

---

## 1. Introduction: What is a Stock Market?

A **Stock Market** is a regulated public marketplace where buyers and sellers trade financial instruments—primarily equity shares (ownership stakes in companies), derivatives, bonds, and exchange-traded funds (ETFs). It plays two foundational economic roles:
1. **Capital Allocation (Primary Market):** Enables companies to raise long-term equity capital from the public and institutional investors to fund expansion, research, and debt retirement.
2. **Liquidity & Price Discovery (Secondary Market):** Provides continuous liquidity for existing securities, allowing investors to exit or enter holdings at transparent, market-determined prices governed by the laws of supply and demand.

```
                           ┌─────────────────────────────┐
                           │   FINANCIAL CAPITAL FLOW    │
                           └──────────────┬──────────────┘
                                          │
                  ┌───────────────────────┴───────────────────────┐
                  ▼                                               ▼
       ┌──────────────────────┐                       ┌──────────────────────┐
       │    PRIMARY MARKET    │                       │   SECONDARY MARKET   │
       │ (Capital Formation)  │                       │  (Liquidity Engine)  │
       ├──────────────────────┤                       ├──────────────────────┤
       │ • Company issues new │                       │ • Investors trade    │
       │   shares (IPO/FPO)   │                       │   existing shares    │
       │ • Funds flow directly│                       │ • Funds transfer     │
       │   to issuer company  │                       │   between investors  │
       │ • Underwriters & DPs │                       │ • NSE, BSE, Brokers, │
       │   facilitate book    │                       │   Clearing Corps     │
       └──────────────────────┘                       └──────────────────────┘
```

---

## 2. Indian Stock Exchanges: NSE vs. BSE

India's securities market is powered by two premier national exchanges regulated by the **Securities and Exchange Board of India (SEBI)**:

| Feature / Dimension | National Stock Exchange of India (NSE) | Bombay Stock Exchange (BSE) |
| :--- | :--- | :--- |
| **Establishment** | Incorporated in 1992; commenced operations in 1994. | Founded in 1875 as *The Native Share & Stock Brokers' Association*. |
| **Historical Significance** | First demutualized, fully electronic screen-based exchange in India. | Oldest stock exchange in Asia. |
| **Flagship Index** | **Nifty 50** | **BSE Sensex** (S&P BSE SENSEX) |
| **Market Share / Dominance** | ~90%+ share in Cash Equities; global leader in Equity Derivatives (F&O). | World leader by total number of listed companies (~5,400+ companies). |
| **Trading Architecture** | NEAT (National Exchange for Automated Trading) / High-frequency Co-location. | BOLT+ (BSE On-Line Trading System based on Deutsche Börse T7 architecture). |
| **Clearing Corporation** | NSE Clearing Limited (NCL) | Indian Clearing Corporation Limited (ICCL) |
| **FinTech Importance** | Primary liquidity hub for algorithmic trading, API order routing, and tick-by-tick market feeds. | Key venue for SME IPOs, retail fixed-income securities, and mutual fund platforms (BSE StAR MF). |

---

## 3. Benchmark Market Indices: Nifty 50 & BSE Sensex

Market indices serve as economic barometers, measuring overall market sentiment, benchmarking mutual fund/portfolio returns, and serving as underlying assets for derivatives contracts.

### Nifty 50
* **Composition:** 50 largest, most liquid Indian blue-chip stocks spanning 13+ sectors listed on the NSE.
* **Base Year & Base Value:** Base Year = 1995; Base Index Value = 1,000.
* **Weighting Methodology:** **Free-Float Market Capitalization Weighted** methodology.

### BSE Sensex
* **Composition:** 30 well-established, financially sound companies representing dominant industrial sectors on the BSE.
* **Base Year & Base Value:** Base Year = 1978–79; Base Index Value = 100.
* **Weighting Methodology:** Free-Float Market Capitalization Weighted methodology.

### Mathematical Formulation
$$\text{Free-Float Market Cap} = \text{Total Shares} \times \text{CMP} \times \text{Free-Float Factor (IWI)}$$

$$\text{Index Value}_t = \left( \frac{\sum_{i=1}^{n} \text{Free-Float Market Cap}_{i, t}}{\text{Base Market Capitalization}} \right) \times \text{Base Index Value}$$

*Where:*
* $\text{CMP}$: Current Market Price
* $\text{IWI}$: Investible Weight Factor (excludes promoter holdings, government stakes, strategic cross-holdings, and lock-in shares).
* $\text{Base Market Capitalization}$: Historical aggregate market capitalization adjusted for corporate actions (stock splits, rights issues, bonus issues).

---

## 4. Public Offerings: Mainboard IPO vs. SME IPO

An **Initial Public Offering (IPO)** is the transitional event where a private company sells its shares to the general public for the first time.

```
       [ Private Company ] ──► Draft Red Herring Prospectus (DRHP) ──► SEBI Approval
                                           │
       ┌───────────────────────────────────┴───────────────────────────────────┐
       ▼                                                                       ▼
┌─────────────────────────────────┐                     ┌─────────────────────────────────┐
│          MAINBOARD IPO          │                     │             SME IPO             │
├─────────────────────────────────┤                     ├─────────────────────────────────┤
│ • Minimum Post-Issue Capital:   │                     │ • Post-Issue Paid-up Capital:   │
│   ₹10 Crore (typically >₹100 Cr)│                     │   Up to ₹25 Crore               │
│ • Profitability Track Record:   │                     │ • Track Record: 2-3 years of    │
│   Tangible assets ≥ ₹3 Cr;      │                     │   operational history; positive │
│   Operating profit in 3/5 years │                     │   EBITDA in 2 recent years      │
│ • Retail Minimum Lot:           │                     │ • Minimum Application Lot:      │
│   ~₹14,000 – ₹15,000            │                     │   ₹1,00,000 – ₹1,40,000         │
│ • Exchange: NSE & BSE Mainboard │                     │ • Exchange: NSE Emerge / BSE SME│
│ • Underwriting: Discretionary   │                     │ • Underwriting: 100% Mandatory; │
│   (hard/soft underwriting)      │                     │   Merchant banker holds ≥15%    │
│ • Retail Quota: 35% (book build)│                     │ • Retail Quota: 50% Minimum     │
└─────────────────────────────────┘                     └─────────────────────────────────┘
```

---

## 5. Market Capitalization & SEBI Categorization

**Market Capitalization** is the aggregate dollar/rupee value of a company's outstanding equity shares:

$$\text{Market Capitalization} = \text{Total Outstanding Shares} \times \text{Current Market Price (CMP)}$$

### SEBI Categorization Framework (Mutual Fund Categorization Circular)
To protect investors and standardize fund mandates, SEBI strictly categorizes all listed stocks based on their 6-month average market capitalization:

| Category | Rank Threshold | Typical Market Cap Range (INR) | Risk / Return Profile | Volatility Profile |
| :--- | :--- | :--- | :--- | :--- |
| **Large Cap** | 1st to 100th | $\ge$ ₹70,000+ Crore | Established market leaders, stable cash flows, institutional favorite. | Low to Moderate |
| **Mid Cap** | 101st to 250th | ₹20,000 to ₹70,000 Crore | High growth potential, capturing market share, scaling operations. | Moderate to High |
| **Small Cap** | 251st and beyond | < ₹20,000 Crore | Early-stage scale, niche operators, higher financial and operational leverage. | High to Very High |
| **Micro Cap** | Sub-segment (< ₹1,000 Cr) | < ₹1,000 Crore | Highly illiquid, prone to information asymmetry, high volatility. | Extreme |

---

## 6. Key Financial Valuation & Performance Ratios

| Metric / Ratio | Mathematical Formula | Definition & FinTech Interpretation |
| :--- | :--- | :--- |
| **Earnings Per Share (EPS)** | $\frac{\text{Net Income} - \text{Preferred Dividends}}{\text{Weighted Average Number of Shares}}$ | Profit allocated to each equity share. Basic EPS uses actual shares; Diluted EPS factors in options, warrants, and convertible debentures. |
| **Price-to-Earnings (P/E)** | $\frac{\text{Current Market Price (CMP)}}{\text{EPS (TTM or Forward)}}$ | Measures market valuation multiple. High P/E signals high growth expectations or overvaluation; low P/E suggests value trap or undervalued bargain. |
| **Price-to-Book (P/B)** | $\frac{\text{CMP}}{\text{Book Value Per Share (BVPS)}} = \frac{\text{Market Cap}}{\text{Total Assets} - \text{Total Liabilities}}$ | Evaluates price relative to accounting net worth. Essential for capital-intensive companies, NBFCs, and commercial banks. |
| **Dividend & Dividend Yield** | $\text{Dividend Yield} = \frac{\text{Dividend Per Share (DPS)}}{\text{CMP}} \times 100$ | Cash return paid directly to shareholders out of retained earnings. High yield signifies defensive, mature cash cows (e.g., PSUs, ITC). |
| **Trading Volume** | $\sum \text{Shares Traded during interval } \Delta t$ | Direct indicator of market interest and liquidity. Data analysts monitor Volume-Weighted Average Price (VWAP) and volume spikes for momentum. |

---

## 7. Corporate Actions: Bonus Shares vs. Stock Split

Corporate actions are formal decisions approved by the Board of Directors that impact the company's financial structure or share count.

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                             CORPORATE ACTION COMPARISON                       │
├──────────────────────────┬──────────────────────────┬─────────────────────────┤
│ Metric / Dimension       │ Bonus Issue (e.g. 1:1)   │ Stock Split (e.g. 10:1) │
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Primary Objective        │ Capitalize accumulated   │ Increase retail         │
│                          │ free reserves & surplus  │ affordability & trading │
│                          │ into equity capital.     │ liquidity.              │
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Face Value (FV)          │ **Unchanged**            │ **Decreases**           │
│                          │ (e.g., remains ₹10)      │ (e.g., ₹10 becomes ₹1)  │
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Shareholder Equity       │ Unchanged in aggregate;  │ Entirely unchanged      │
│                          │ Reserves $\downarrow$,   │ across all equity lines.│
│                          │ Share Capital $\uparrow$ │                         │
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Total Outstanding Shares │ Increases by ratio       │ Increases by split ratio│
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Impact on Share Price    │ Price drops inversely to │ Price drops inversely to│
│                          │ preserve market cap.     │ split ratio.            │
├──────────────────────────┼──────────────────────────┼─────────────────────────┤
│ Shareholder Value        │ Mathematically neutral.  │ Mathematically neutral. │
└──────────────────────────┴──────────────────────────┴─────────────────────────┘
```

---

## 8. Financial Statements: The Triad of Fundamental Analysis

For data analysts at Bluestock, financial statements are the raw tabular data pipelines representing corporate health:

```
                          ┌────────────────────────────┐
                          │   BALANCE SHEET (Snapshot) │
                          │  Assets = Liab + Equity    │
                          └─────────────┬──────────────┘
                                        │ Net Income feeds Reserves
                                        ▼
                          ┌────────────────────────────┐
                          │  PROFIT & LOSS (Flow/Period)│
                          │   Revenue - Expenses = PAT │
                          └─────────────┬──────────────┘
                                        │ Reconciles Non-Cash & Working Capital
                                        ▼
                          ┌────────────────────────────┐
                          │ CASH FLOW STATEMENT (Cash) │
                          │   CFO + CFI + CFF = ΔCash  │
                          └────────────────────────────┘
```

1. **Balance Sheet:** Point-in-time snapshot of what a business owns (Assets) and owes (Liabilities), balancing against Shareholders' Funds.
2. **Profit & Loss Statement (P&L):** Performance ledger over a reporting period (Quarterly/Annual), tracking Revenue from Operations, COGS, EBITDA, Depreciation, Finance Costs, and Net Profit After Tax (PAT).
3. **Cash Flow Statement:** Reconciles accrual accounting to physical cash across:
   - **Operating Activities (CFO):** Core business cash generation.
   - **Investing Activities (CFI):** Capital expenditures (Capex) and investment acquisitions.
   - **Financing Activities (CFF):** Debt issuance/repayment, dividends distributed, and share buybacks.

---

## 9. FinTech Data Analyst Applications

At a FinTech platform like Bluestock:
* **Algorithmic Screener Engines:** Queries filtering stocks by $P/E < \text{Sector Median}$, $ROE > 20\%$, and $\text{Volume} > 5\times \text{20-day SMA}$.
* **Real-Time Margin & Risk Systems (RMS):** Calculating collateral haircut percentages based on Market Cap tier and 30-day historical volatility.
* **Smart Alert Pipelines:** Generating automated user push notifications for dividend record dates, quarterly earnings surprises, and corporate action ex-dates.
