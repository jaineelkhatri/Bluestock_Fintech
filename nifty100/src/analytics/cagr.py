"""Calculate growth using the same fiscal closing month."""

from collections.abc import Mapping


def previous_period(period: str, years: int) -> str:
    """Return the reporting period a given number of years earlier."""
    year, month = period.split("-")
    return f"{int(year) - years:04d}-{month}"


def calculate_cagr(
    start: float | None, end: float | None, years: int
) -> tuple[float | None, str | None]:
    """Return percentage growth or the reason it cannot be computed."""
    if years <= 0:
        raise ValueError("The growth window must be positive")
    if start is None or end is None:
        return None, "INSUFFICIENT"
    if start == 0:
        return None, "ZERO_BASE"
    if start < 0:
        if end > 0:
            return None, "TURNAROUND"
        return None, "BOTH_NEGATIVE" if end < 0 else "STOPPED_LOSS"
    if end < 0:
        return None, "DECLINE_TO_LOSS"
    return ((end / start) ** (1 / years) - 1) * 100, None


def period_growth(
    history: Mapping[str, float | None], period: str, years: int
) -> tuple[float | None, str | None]:
    """Calculate growth between a reporting period and its same-month base."""
    return calculate_cagr(
        history.get(previous_period(period, years)), history.get(period), years
    )
