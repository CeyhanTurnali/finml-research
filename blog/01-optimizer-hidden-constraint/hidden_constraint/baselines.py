import numpy as np
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

TRADING_DAYS = 252

def equal_weights(n: int) -> np.ndarray:
    return np.full(n, 1.0 / n)

def ledoit_wolf_cov(window: np.ndarray)-> np.ndarray:
    return LedoitWolf().fit(window).covariance_*TRADING_DAYS

def long_only_gmv(cov: np.ndarray)-> np.ndarray:
    n=cov.shape[0]
    result=minimize(
        lambda w: w @ cov @ w,
        x0=equal_weights(n),
        jac=lambda w: 2 * cov @ w,
        bounds=[(0.0, 1.0)] * n,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1.0}],
        method="SLSQP",
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    if not result.success:
        raise RuntimeError(f"long-only GMV did not converge: {result.message}")
    return result.x