# Technical Guide: REST APIs, JSON Architecture & Data Extraction
**Module:** Web APIs & Data Ingestion Pipelines  
**Author:** Data Analyst Intern | Bluestock Fintech  
**Target:** FinTech Analytics, Engineering & Product Teams  
**Date:** November 2026  

---

## 1. What is an API?

An **API (Application Programming Interface)** is a formalized set of communication protocols, routines, and definitions that allows two separate software applications to interact and exchange data without needing to know the internal implementation of the other.

In the FinTech ecosystem, APIs power virtually every interaction:
* Placing an equity trade on NSE/BSE through a brokerage engine.
* Fetching live tick-by-tick market quotes and depth.
* Querying bank accounts via UPI / Account Aggregator frameworks.
* Linking client Demat holdings through depository APIs (NSDL / CDSL).

```
┌─────────────────┐           HTTP Request (JSON / GET/POST)           ┌──────────────────┐
│                 ├───────────────────────────────────────────────────►│                  │
│  Client App     │                                                    │  FinTech Backend │
│ (React / Python)│◄───────────────────────────────────────────────────┤  API Server      │
└─────────────────┘           HTTP Response (Status 200 + JSON)        └──────────────────┘
```

---

## 2. HTTP Protocol & Methods in FinTech Applications

REST (Representational State Transfer) is an architectural style built on the stateless HTTP/HTTPS protocol.

### Core HTTP Methods
| Method | Idempotent? | FinTech Purpose | Real-World FinTech Example |
| :--- | :--- | :--- | :--- |
| **GET** | Yes | Read/Retrieve financial data without modifying server state. | `GET /v1/market/quote?symbol=TCS` (Fetch latest CMP). |
| **POST** | No | Create a new resource or execute a non-idempotent action. | `POST /v1/orders/place` (Submit a new buy/sell order). |
| **PUT** | Yes | Completely replace/update an existing resource. | `PUT /v1/user/profile` (Update user address / KYC details). |
| **PATCH** | No / Contextual | Partially modify an existing resource. | `PATCH /v1/orders/modify` (Change limit price from ₹4100 to ₹4120). |
| **DELETE**| Yes | Remove or cancel a resource. | `DELETE /v1/orders/cancel?order_id=98412` (Cancel open limit order). |

### HTTP Status Codes Quick Reference
* **2xx Success:** `200 OK` (Standard success), `201 Created` (Order or watchlist created).
* **3xx Redirection:** `301 Moved Permanently`, `304 Not Modified` (Cached client data).
* **4xx Client Errors:** `400 Bad Request` (Invalid syntax/parameters), `401 Unauthorized` (Missing/expired token), `403 Forbidden` (User lacks Demat trading permission), `404 Not Found` (Scrip ticker not found), `429 Too Many Requests` (Rate limit exceeded).
* **5xx Server Errors:** `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable` (Exchange matching engine downtime).

---

## 3. JSON Format Deep-Dive

**JSON (JavaScript Object Notation)** is the industry-standard, lightweight, text-based data interchange format.

### Key Syntax Rules:
1. Data is represented in key-value pairs enclosed in `{}` (Objects) or ordered lists in `[]` (Arrays).
2. Keys must strictly be strings enclosed in double quotes (`"key"`).
3. Supported value types: `string`, `number` (integer/float), `boolean` (`true`/`false`), `array`, `object`, and `null`.

### Sample FinTech JSON Payload:
```json
{
  "status": "success",
  "exchange": "NSE",
  "symbol": "TCS",
  "cmp": 4150.00,
  "change_pct": 1.25,
  "volume": 2451980,
  "circuit_limits": {
    "upper": 4565.00,
    "lower": 3735.00
  },
  "bid_ask_depth": [
    {"bid_price": 4149.80, "bid_qty": 500, "ask_price": 4150.00, "ask_qty": 350},
    {"bid_price": 4149.50, "bid_qty": 1200, "ask_price": 4150.25, "ask_qty": 800}
  ]
}
```

---

## 4. Query Parameters vs. Path Variables vs. Request Body

* **Path Parameters:** Embedded directly in the URL path to identify a specific entity.  
  *Example:* `https://api.bluestock.in/v1/stocks/TCS`
* **Query Parameters:** Key-value pairs appended after `?` separated by `&`, used for filtering, sorting, and pagination.  
  *Example:* `https://api.bluestock.in/v1/screeners?market_cap=large_cap&min_pe=15&max_pe=30&sort=desc`
* **Request Body:** Data transmitted in the HTTP body (typically JSON), used in `POST`/`PUT`/`PATCH` to convey complex data structures.

---

## 5. API Authentication Mechanisms

Financial APIs handle sensitive capital and personal identity data; hence, security is paramount:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       FINTECH AUTHENTICATION PATTERNS                       │
├─────────────────────┬───────────────────────────┬───────────────────────────┤
│ Auth Mechanism      │ Implementation Details    │ FinTech Use Case          │
├─────────────────────┼───────────────────────────┼───────────────────────────┤
│ **API Key**         │ Token passed in Header    │ Market data feeds,        │
│                     │ (`X-API-KEY: secret123`)  │ historical quote queries. │
├─────────────────────┼───────────────────────────┼───────────────────────────┤
│ **Bearer Token      │ Cryptographically signed  │ Mobile and Web apps       │
│ (JWT)**             │ claims with expiry (TTL)  │ session management after  │
│                     │ (`Authorization: Bearer`) │ 2FA / TOTP authentication.│
├─────────────────────┼───────────────────────────┼───────────────────────────┤
│ **OAuth 2.0 /       │ Delegated authorization   │ Connecting trading bots,  │
│ OpenID Connect**    │ flow with Refresh Tokens  │ third-party tax platforms │
│                     │ and Scoped Permissions    │ (e.g., Quicko, Smallcase).│
└─────────────────────┴───────────────────────────┴───────────────────────────┘
```

---

## 6. Testing APIs with Postman or Bruno

### Step-by-Step Workflow:
1. **Import the Collection:** Open Postman or Bruno, click **Import**, and select [`bluestock_fintech_api_collection.json`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/bluestock_fintech_api_collection.json).
2. **Configure Environment Variables:** Set `BLUESTOCK_API_KEY` and `JWT_ACCESS_TOKEN`.
3. **Execute Requests:** Run GET queries against public endpoints and inspect Status Code (`200 OK`), Headers (`Content-Type`, `Date`), and JSON Body.
4. **Assert Postman Tests:**
   ```javascript
   pm.test("Status code is 200 OK", function () {
       pm.response.to.have.status(200);
   });
   pm.test("Response contains valid exchange rate data", function () {
       var jsonData = pm.response.json();
       pm.expect(jsonData.result).to.eql("success");
       pm.expect(jsonData.rates).to.have.property("INR");
   });
   ```

---

## 7. Python ETL Pipeline Implementation & Data Conversion

The automated pipeline implemented in [`api_data_extractor.py`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/api_data_extractor.py):
1. **Extract:** Issues an authenticated HTTP GET request to `https://open.er-api.com/v6/latest/USD`, handling timeout and connection retry logic.
2. **Inspect & Persist Raw Payload:** Writes the unfiltered API response to [`raw_market_data.json`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/raw_market_data.json) for auditing.
3. **Transform:**
   - Unpacks nested dictionary of 166 currency rates.
   - Calculates cross-currency values relative to the Indian Rupee (INR) and inverse multipliers.
   - Enriches records with regional classifications and asset tiers.
4. **Load (CSV Export):** Generates [`financial_market_data.csv`](file:///c:/Users/Jaineel/OneDrive/Desktop/Bluestock_intern/Week_2/Task_2_REST_APIs_and_JSON/financial_market_data.csv) for quantitative downstream analytics.
