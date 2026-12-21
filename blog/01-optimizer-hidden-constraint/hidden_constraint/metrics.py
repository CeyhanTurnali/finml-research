import numpy as np

TRADING_DAYS = 252

def annual_vol(daily_returns: np.ndarray) -> float:
    return float(np.std(daily_returns, ddof=1) * np.sqrt(TRADING_DAYS))

def sharpe(daily_returns: np.ndarray)->tuple[float, float]:
    sr=daily_returns.mean() *TRADING_DAYS/annual_vol(daily_returns)
    years=len(daily_returns)/TRADING_DAYS
    se=np.sqrt(1+0.5*sr**2/years)
    return float(sr), float(se)

def gross_leverage(w: np.ndarray) -> float:
    return float(np.abs(w).sum())


def effective_n(w: np.ndarray) -> float:
    return float(1.0 / np.sum(w**2))


def max_weight(w: np.ndarray) -> float:
    return float(np.abs(w).max())

def turnover(w_new: np.ndarray, w_old: np.ndarray) -> float:
    return float(np.abs(w_new - w_old).sum())
