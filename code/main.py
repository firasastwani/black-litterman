"""
Testing module for Black-Litterman and Markowitz portfolio optimization.

Allows you to easily input a portfolio and views, run Black-Litterman,
and optionally compare against a traditional Markowitz optimization.
"""

from black_litterman import black_litterman_optimization, markowitz_optimization


def main():
    """
    Run Black-Litterman optimization, with optional Markowitz comparison.

    Edit the tickers/views below to test different scenarios.
    """

    # Portfolio: list of tickers to include
    tickers = ["AAPL", "MSFT", "GOOGL", "META", "AMZN"]

    # Views: investor expectations
    # - return: expected annual return (e.g. 0.15 = 15%)
    # - confidence: between 0 and 1
    views = [
        {"ticker": "AAPL", "return": 0.15, "confidence": 0.8},
        {"ticker": "MSFT", "return": 0.12, "confidence": 0.7},
        {"ticker": "GOOGL", "return": 0.10, "confidence": 0.6},
    ]

    # Toggle Markowitz comparison
    compare_markowitz = True

    # Run Black-Litterman
    print("\n" + "=" * 70)
    print("BLACK-LITTERMAN OPTIMIZATION")
    print("=" * 70)
    result_bl = black_litterman_optimization(tickers=tickers, views=views)

    # Optional Markowitz comparison
    if compare_markowitz:
        print("\n" + "=" * 70)
        print("MARKOWITZ OPTIMIZATION (for comparison)")
        print("=" * 70)
        result_markowitz = markowitz_optimization(tickers=tickers)

        print("\n" + "=" * 70)
        print("COMPARISON SUMMARY")
        print("=" * 70)
        print(f"\n{'Metric':<25} {'Black-Litterman':<20} {'Markowitz':<20}")
        print("-" * 70)
        print(
            f"{'Expected Return':<25} {result_bl['expected_return']:>18.2%}  {result_markowitz['expected_return']:>18.2%}"
        )
        print(
            f"{'Volatility':<25} {result_bl['volatility']:>18.2%}  {result_markowitz['volatility']:>18.2%}"
        )
        print(
            f"{'Sharpe Ratio':<25} {result_bl['sharpe_ratio']:>18.4f}  {result_markowitz['sharpe_ratio']:>18.4f}"
        )
        print("=" * 70)


if __name__ == "__main__":
    main()