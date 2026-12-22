from collections.abc import Iterator

import numpy as np
import pandas as pd

from .baselines import equal_weights, ledoit_wolf_cov, long_only_gmv
from .metrics import effective_n, gross_leverage, max_weight, turnover
from .objective import closed_form, variance
from .optimizers import METHODS, optimize

TRADING_DAYS = 252
HOLD = 21  
CHECKPOINTS = [0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]
EXACT = np.inf  

TRADING_DAYS = 252
HOLD = 21

def sample_cov(window: pd.DataFrame) -> np.ndarray:
    return np.cov(window.to_numpy(), rowvar=False) * TRADING_DAYS

def rolling_windows(
    returns: pd.DataFrame, lookback: int, hold: int = HOLD
) -> Iterator[tuple[pd.DataFrame, pd.DataFrame]]:
    for end in range(lookback, len(returns), hold):
        yield returns.iloc[end - lookback : end], returns.iloc[end : end + hold]

def window_portfolios(
        train:pd.DataFrame,checkpoints: list [int]
) -> tuple[dict[tuple[str,float],np.ndarray], np.ndarray]:
    cov = sample_cov(train)
    portfolios = {
        ("1/N", 0): equal_weights(cov.shape[0]),
        ("exact GMV", EXACT): closed_form(cov),
        ("Ledoit-Wolf", EXACT): closed_form(ledoit_wolf_cov(train.to_numpy())),
        ("long-only", EXACT): long_only_gmv(cov),
    }
    for method in METHODS:
        for step,w in optimize(cov,method,checkpoints).items():
            portfolios[(method,step)] = w
    return portfolios,cov
            