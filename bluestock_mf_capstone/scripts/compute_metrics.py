"""Calculate returns and risk measures from the supplied historical NAV series."""

import numpy as np
import pandas as pd

TRADING_DAYS = 252
# The supplied files contain closes, not verified total-return counterparts.
BENCHMARK_PROXIES = {
    "NIFTY 50 TRI": "NIFTY50",
    "NIFTY 100 TRI": "NIFTY100",
    "NIFTY 500 TRI": "NIFTY500",
    "NIFTY Midcap 150 TRI": "NIFTY_MIDCAP150",
    "BSE 250 SmallCap TRI": "BSE_SMALLCAP",
    "CRISIL Liquid Fund AI Index": "CRISIL_LIQUID",
    "CRISIL Dynamic Gilt Index": "CRISIL_GILT",
}


def compute_metrics(nav, benchmarks, funds, annual_risk_free=0.06):
    """Return scheme metrics, benchmark regressions and matched tracking errors.

    CAGR uses 252 observations per year. Risk estimates use observed daily
    changes. Benchmark measures use only dates shared with the labeled comparison proxy.
    """
    index_levels = benchmarks.pivot(index="date", columns="index_name", values="close_value")
    metadata = funds.set_index("amfi_code")
    rows = []
    for code, history in nav.groupby("amfi_code"):
        prices = history.sort_values("date").set_index("date")["nav"]
        returns = prices.pct_change().dropna()
        fund = metadata.loc[code]
        row = {"amfi_code": code, "scheme_name": fund.scheme_name,
               "category": fund.category, "benchmark": fund.benchmark,
               "observations": len(returns)}
        for years in (1, 3, 5):
            window = TRADING_DAYS * years
            row[f"cagr_{years}yr"] = ((prices.iloc[-1] / prices.iloc[-window - 1]) ** (1 / years) - 1
                                      if len(prices) > window else np.nan)
        excess = returns - ((1 + annual_risk_free) ** (1 / TRADING_DAYS) - 1)
        volatility = returns.std()
        downside = np.sqrt(excess.clip(upper=0).pow(2).mean())
        row.update(ann_volatility=volatility * np.sqrt(TRADING_DAYS),
                   sharpe_ratio=excess.mean() / volatility * np.sqrt(TRADING_DAYS) if volatility > 0 else np.nan,
                   sortino_ratio=excess.mean() / downside * np.sqrt(TRADING_DAYS) if downside > 0 else np.nan,
                   max_drawdown=(prices / prices.cummax() - 1).min())
        row.update(benchmark_observations=0, beta=np.nan, alpha_ann=np.nan, tracking_error=np.nan)
        row["historical_var_95"] = max(0, -returns.quantile(0.05))
        proxy = BENCHMARK_PROXIES.get(fund.benchmark, fund.benchmark)
        row["comparison_index"] = proxy if proxy in index_levels else None
        if proxy in index_levels:
            matched = pd.concat([prices, index_levels[proxy]], axis=1).dropna()
            if len(matched) > 2:
                pair = matched.pct_change().dropna()
                actual, benchmark = pair.iloc[:, 0], pair.iloc[:, 1]
                daily_rf = (1 + annual_risk_free) ** (1 / TRADING_DAYS) - 1
                variance = benchmark.var()
                if variance > 0:
                    beta = actual.cov(benchmark) / variance
                    row.update(beta=beta, alpha_ann=TRADING_DAYS *
                               ((actual.mean() - daily_rf) - beta * (benchmark.mean() - daily_rf)))
                row.update(benchmark_observations=len(pair),
                           tracking_error=(actual - benchmark).std() * np.sqrt(TRADING_DAYS))
        rows.append(row)
    metrics = pd.DataFrame(rows)
    benchmark_columns = ["amfi_code", "scheme_name", "benchmark", "comparison_index", "benchmark_observations"]
    return (metrics, metrics[benchmark_columns + ["alpha_ann", "beta"]],
            metrics[benchmark_columns + ["tracking_error"]])
