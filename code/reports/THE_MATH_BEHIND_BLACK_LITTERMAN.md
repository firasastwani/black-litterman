# The Math Behind Black-Litterman

The Black-Litterman model combines market equilibrium returns with investor views using Bayesian inference. The implementation follows three key mathematical steps:

## 1. Market Equilibrium Returns (Reverse Optimization)

The model starts by deriving implied equilibrium returns from market weights using reverse optimization:

$$\pi = \lambda \Sigma w_{mkt}$$

where:
- $\pi$ = equilibrium returns vector
- $\lambda$ = risk aversion parameter (default: 2.5)
- $\Sigma$ = covariance matrix
- $w_{mkt}$ = market capitalization weights

This is implemented in `calculate_equilibrium_returns()`:

```83:102:code/black_litterman.py
def calculate_equilibrium_returns(
        cov_matrix: pd.DataFrame, 
        market_weights: np.ndarray,
        risk_aversion: float = 2.5):
    
    if isinstance(cov_matrix, pd.DataFrame):
        cov_array = cov_matrix.values
        tickers = cov_matrix.columns
    else: 
        cov_array = cov_matrix
        tickers = None

    # @ is the matrix multiplication operator in numpy
    equilibrium_returns = risk_aversion * cov_array @ market_weights

    if tickers is not None: 
        equilibrium_returns = pd.Series(equilibrium_returns, index=tickers)


    return equilibrium_returns
```

## 2. Investor Views Representation

Investor views are encoded in three matrices:
- **P**: Pick matrix linking views to assets (views × assets)
- **Q**: Expected return vector for each view
- **Ω**: Uncertainty matrix (diagonal, where $\Omega_{ii} = \frac{1 - \text{confidence}_i}{\text{confidence}_i}$)

Higher confidence reduces uncertainty, giving views more weight in the final posterior.

## 3. Bayesian Posterior Calculation

The Black-Litterman posterior expected returns combine the equilibrium prior with investor views:

$$\mu_{BL} = \left[(\tau\Sigma)^{-1} + P'\Omega^{-1}P\right]^{-1} \times \left[(\tau\Sigma)^{-1}\pi + P'\Omega^{-1}Q\right]$$

The posterior covariance matrix is:

$$\Sigma_{BL} = \Sigma + \left[(\tau\Sigma)^{-1} + P'\Omega^{-1}P\right]^{-1}$$

where $\tau$ (default: 0.05) scales the uncertainty in the prior. This is implemented in `calculate_black_litterman()`:

```126:171:code/black_litterman.py
def calculate_black_litterman(
        pi: np.ndarray, 
        cov_matrix: np.ndarray,
        P: np.ndarray,
        Q: np.ndarray,
        omega: np.ndarray,
        tau: float = 0.05):
    

    # make sure all of the inputs are numpy arrays
    pi = np.asarray(pi).flatten()
    cov_matrix = np.asarray(cov_matrix)
    P = np.asanyarray(P)
    Q = np.asanyarray(Q)
    omega = np.asanyarray(omega)

    # Scale covariance by tau
    tau_sigma = tau * cov_matrix

    # Find inverse matricies
    tau_sigma_inv = np.linalg.inv(tau_sigma)
    omega_inv = np.linalg.inv(omega)

    # Calculate posterior expected returns
    # μ_BL = [(τΣ)^(-1) + P'Ω^(-1)P]^(-1) × [(τΣ)^(-1)π + P'Ω^(-1)Q]

    # Middle term: (τΣ)^(-1) + P'Ω^(-1)P

    middle = tau_sigma_inv + P.T @ omega_inv @ P
    middle_inv = np.linalg.inv(middle)

    # right hand side: (τΣ)^(-1)π + P'Ω^(-1)Q
    rhs = tau_sigma_inv @ pi + P.T @ omega_inv @ Q

    # Posterior mean
    mu_bl = middle_inv @ rhs

    # Calculate posterior covariance
    # Σ_BL = Σ + [(τΣ)^(-1) + P'Ω^(-1)P]^(-1)
    sigma_bl = cov_matrix + middle_inv

    print(f"Black-Litterman posterior calculated")
    print(f"  Mean return: {mu_bl.mean():.6f}")
    print(f"  Avg volatility: {np.sqrt(np.diag(sigma_bl)).mean():.6f}")

    return mu_bl, sigma_bl
```

The formula weights the equilibrium returns and views inversely by their uncertainty: high-confidence views ($\Omega_{ii} \to 0$) dominate, while low-confidence views have minimal impact, allowing the model to blend market information with investor insights.


