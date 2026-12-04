"""Rank schemes for research using available historical risk and return evidence."""


def build_scorecard(metrics):
    """Average percentile ranks for 3Y CAGR, Sharpe and maximum drawdown."""
    columns = ["cagr_3yr", "sharpe_ratio", "max_drawdown"]
    scorecard = metrics.copy()
    scorecard["research_score"] = metrics[columns].rank(pct=True).mean(axis=1, skipna=False)
    scorecard["score_rank"] = scorecard["research_score"].rank(ascending=False, method="min")
    return scorecard.sort_values(["score_rank", "amfi_code"])
