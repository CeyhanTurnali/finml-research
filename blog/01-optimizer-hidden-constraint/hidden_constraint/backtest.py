from collections.abc import Iterator

import numpy as np
import pandas as pd

TRADING_DAYS = 252
HOLD = 21

def sample_cov(window: pd.DataFrame) -> np.ndarray:
    return np.cov(window.to_numpy(), rowvar=False) * TRADING_DAYS

def rolling_windows(
    returns: pd.DataFrame, lookback: int, hold: int = HOLD
) -> Iterator[tuple[pd.DataFrame, pd.DataFrame]]:
    for end in range(lookback, len(returns), hold):
        yield returns.iloc[end - lookback : end], returns.iloc[end : end + hold]