CREATE TABLE companies (
    id TEXT NOT NULL PRIMARY KEY,
    company_logo TEXT,
    company_name TEXT NOT NULL,
    chart_link TEXT,
    about_company TEXT,
    website TEXT,
    nse_profile TEXT,
    bse_profile TEXT,
    face_value REAL,
    book_value REAL,
    roce_percentage REAL,
    roe_percentage REAL
) STRICT;

CREATE TABLE profitandloss (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    year TEXT NOT NULL CHECK (year GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]' AND substr(year, 6, 2) BETWEEN '01' AND '12'),
    sales REAL,
    expenses REAL,
    operating_profit REAL,
    opm_percentage REAL,
    other_income REAL,
    interest REAL,
    depreciation REAL,
    profit_before_tax REAL,
    tax_percentage REAL,
    net_profit REAL,
    eps REAL,
    dividend_payout REAL,
    UNIQUE (company_id, year)
) STRICT;

CREATE TABLE balancesheet (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    year TEXT NOT NULL CHECK (year GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]' AND substr(year, 6, 2) BETWEEN '01' AND '12'),
    equity_capital REAL,
    reserves REAL,
    borrowings REAL,
    other_liabilities REAL,
    total_liabilities REAL,
    fixed_assets REAL,
    cwip REAL,
    investments REAL,
    other_asset REAL,
    total_assets REAL,
    UNIQUE (company_id, year)
) STRICT;

CREATE TABLE cashflow (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    year TEXT NOT NULL CHECK (year GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]' AND substr(year, 6, 2) BETWEEN '01' AND '12'),
    operating_activity REAL,
    investing_activity REAL,
    financing_activity REAL,
    net_cash_flow REAL,
    UNIQUE (company_id, year)
) STRICT;

CREATE TABLE analysis (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    compounded_sales_growth TEXT,
    compounded_profit_growth TEXT,
    stock_price_cagr TEXT,
    roe TEXT
) STRICT;

CREATE TABLE documents (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    Year INTEGER NOT NULL,
    Annual_Report TEXT,
    UNIQUE (company_id, Year)
) STRICT;

CREATE TABLE prosandcons (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    pros TEXT,
    cons TEXT
) STRICT;

CREATE TABLE sectors (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    broad_sector TEXT NOT NULL,
    sub_sector TEXT,
    index_weight_pct REAL,
    market_cap_category TEXT,
    UNIQUE (company_id)
) STRICT;

CREATE TABLE stock_prices (
    id INTEGER NOT NULL PRIMARY KEY,
    company_id TEXT NOT NULL REFERENCES companies(id),
    date TEXT NOT NULL,
    open_price REAL,
    high_price REAL,
    low_price REAL,
    close_price REAL,
    volume INTEGER,
    adjusted_close REAL,
    UNIQUE (company_id, date)
) STRICT;

CREATE TABLE peer_groups (
    id INTEGER NOT NULL PRIMARY KEY,
    peer_group_name TEXT NOT NULL,
    company_id TEXT NOT NULL REFERENCES companies(id),
    is_benchmark INTEGER NOT NULL CHECK (is_benchmark IN (0, 1)),
    UNIQUE (peer_group_name, company_id)
) STRICT;

CREATE INDEX analysis_company_idx ON analysis(company_id);
CREATE INDEX prosandcons_company_idx ON prosandcons(company_id);
CREATE INDEX peer_groups_company_idx ON peer_groups(company_id);

