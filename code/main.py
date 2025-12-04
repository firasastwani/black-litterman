"""
Testing module for Black-Litterman portfolio optimization

Allows users to easily input their views and portfolios to test the model.
"""

from black_litterman import black_litterman_optimization


def main():
    """
    Test Black-Litterman optimization with user-defined portfolio and views.
    Modify the tickers and views below to test different scenarios.
    """
    
    # Portfolio: List of stock tickers to optimize
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'META', 'AMZN']
    
    # Views: Investor's expectations for specific stocks
    # Format: {"ticker": "SYMBOL", "return": expected_return, "confidence": 0.0-1.0}
    # - return: Expected annual return (e.g., 0.15 = 15%)
    # - confidence: How confident you are (0.0 = not confident, 1.0 = very confident)
    views = [
        {"ticker": "AAPL", "return": 0.15, "confidence": 0.8},
        {"ticker": "MSFT", "return": 0.12, "confidence": 0.7},
        {"ticker": "GOOGL", "return": 0.10, "confidence": 0.6}
    ]
    
    # Run optimization
    result = black_litterman_optimization(
        tickers=tickers,
        views=views
    )
    
    # Display results
    print("\n" + "=" * 70)
    print("OPTIMIZATION COMPLETE")
    print("=" * 70)
    print(f"\nPortfolio Metrics (Annualized):")
    print(f"  Expected Return:  {result['expected_return']:.2%}")
    print(f"  Volatility:       {result['volatility']:.2%}")
    print(f"  Sharpe Ratio:     {result['sharpe_ratio']:.4f}")
    
    print(f"\nOptimal Portfolio Weights:")
    for ticker, weight in result['optimal_weights'].items():
        print(f"  {ticker:6s}: {weight:7.2%}")
    print("=" * 70)


if __name__ == "__main__":
    main()