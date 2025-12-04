"""
Comprehensive testing script for Black-Litterman vs Markowitz optimization.

The script runs multiple portfolio scenarios, varies investor views, and
compares the resulting allocations and performance metrics. It also
generates simple visuals (bar charts) to support a written report.

Run with:  python test_black_litterman_analysis.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, TypedDict, cast

import matplotlib.pyplot as plt
import pandas as pd

from black_litterman import black_litterman_optimization, markowitz_optimization


REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)


View = TypedDict(
    "View",
    {
        "ticker": str,
        "return": float,
        "confidence": float,
    },
)


class Scenario(TypedDict):
    name: str
    tickers: List[str]
    views: List[View]
    notes: str


class ViewScenario(TypedDict):
    name: str
    tickers: List[str]
    views: List[View]


SCENARIOS: List[Scenario] = [
    {
        "name": "Large Cap Tech (Baseline)",
        "tickers": ["AAPL", "MSFT", "GOOGL", "META", "AMZN"],
        "views": [
            {"ticker": "AAPL", "return": 0.15, "confidence": 0.8},
            {"ticker": "MSFT", "return": 0.12, "confidence": 0.7},
            {"ticker": "GOOGL", "return": 0.10, "confidence": 0.6},
        ],
        "notes": "Baseline scenario using familiar mega-cap names.",
    },
    {
        "name": "Energy + Industrials Diversification",
        "tickers": ["XOM", "CVX", "CAT", "DE", "LMT"],
        "views": [
            {"ticker": "XOM", "return": 0.11, "confidence": 0.6},
            {"ticker": "CVX", "return": 0.09, "confidence": 0.5},
            {"ticker": "CAT", "return": 0.13, "confidence": 0.7},
            {"ticker": "LMT", "return": 0.08, "confidence": 0.4},
        ],
        "notes": "Cyclical mix to test how BL handles sector shifts.",
    },
    {
        "name": "Defensive Dividend Focus",
        "tickers": ["JNJ", "PG", "KO", "PEP", "WMT"],
        "views": [
            {"ticker": "JNJ", "return": 0.08, "confidence": 0.6},
            {"ticker": "PG", "return": 0.07, "confidence": 0.6},
            {"ticker": "KO", "return": 0.06, "confidence": 0.5},
        ],
        "notes": "Lower-volatility names to compare risk dynamics.",
    },
]


VIEW_VARIATIONS: List[ViewScenario] = [
    {
        "name": "Tech Views - High Confidence",
        "tickers": ["AAPL", "MSFT", "GOOGL", "META", "AMZN"],
        "views": [
            {"ticker": "AAPL", "return": 0.18, "confidence": 0.95},
            {"ticker": "MSFT", "return": 0.14, "confidence": 0.9},
            {"ticker": "GOOGL", "return": 0.12, "confidence": 0.9},
        ],
    },
    {
        "name": "Tech Views - Low Confidence",
        "tickers": ["AAPL", "MSFT", "GOOGL", "META", "AMZN"],
        "views": [
            {"ticker": "AAPL", "return": 0.18, "confidence": 0.3},
            {"ticker": "MSFT", "return": 0.14, "confidence": 0.3},
            {"ticker": "GOOGL", "return": 0.12, "confidence": 0.3},
        ],
    },
]


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
        .replace("__", "_")
    )


def plot_weight_comparison(
    scenario_name: str, bl_weights: pd.Series, mk_weights: pd.Series
) -> Path:
    """Save bar chart comparing BL vs Markowitz weights."""

    weights_df = pd.concat(
        [bl_weights.rename("Black-Litterman"), mk_weights.rename("Markowitz")],
        axis=1,
    )
    weights_df.plot(kind="bar", figsize=(10, 5))
    plt.title(f"Optimal Weights - {scenario_name}")
    plt.ylabel("Portfolio Weight")
    plt.tight_layout()

    file_path = REPORT_DIR / f"weights_{slugify(scenario_name)}.png"
    plt.savefig(file_path, dpi=200)
    plt.close()
    return file_path


def summarize_metrics(
    scenario_name: str,
    bl_result: Dict[str, object],
    markowitz_result: Dict[str, object],
) -> pd.DataFrame:
    """Create a DataFrame summary of key metrics."""
    data = {
        "Scenario": scenario_name,
        "BL Expected Return": bl_result["expected_return"],
        "BL Volatility": bl_result["volatility"],
        "BL Sharpe": bl_result["sharpe_ratio"],
        "Markowitz Expected Return": markowitz_result["expected_return"],
        "Markowitz Volatility": markowitz_result["volatility"],
        "Markowitz Sharpe": markowitz_result["sharpe_ratio"],
    }
    return pd.DataFrame([data])


def analyze_scenarios() -> pd.DataFrame:
    """Run base scenarios and generate visuals + summaries."""
    summaries = []
    for scenario in SCENARIOS:
        name = scenario["name"]
        print("\n" + "=" * 80)
        print(f"SCENARIO: {name}")
        print(f"Notes: {scenario['notes']}")
        print("=" * 80)

        tickers: List[str] = scenario["tickers"]
        views = cast(List[Dict[str, Any]], scenario["views"])

        bl_result = black_litterman_optimization(tickers=tickers, views=views)
        mk_result = markowitz_optimization(tickers=tickers)

        weight_plot = plot_weight_comparison(
            name,
            bl_result["optimal_weights"],
            mk_result["optimal_weights"],
        )
        print(f"Saved weight comparison chart: {weight_plot}")

        summary_df = summarize_metrics(name, bl_result, mk_result)
        summaries.append(summary_df)

        # JSON dump for report appendix
        json_path = REPORT_DIR / f"details_{slugify(name)}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "scenario": scenario,
                    "black_litterman": serialize_result(bl_result),
                    "markowitz": serialize_result(mk_result),
                },
                f,
                indent=2,
            )
        print(f"Saved detailed results: {json_path}")

    return pd.concat(summaries, ignore_index=True)


def serialize_result(result: Dict[str, object]) -> Dict[str, object]:
    """Convert result dict into JSON-friendly format."""
    serialized = {}
    for key, value in result.items():
        if isinstance(value, (pd.Series, pd.DataFrame)):
            serialized[key] = value.to_dict()
        else:
            serialized[key] = value
    return serialized


def analyze_view_sensitivity(base_views: List[Dict[str, float]]) -> None:
    """Show how confidence changes affect BL allocations."""
    tickers = ["AAPL", "MSFT", "GOOGL", "META", "AMZN"]

    print("\n" + "=" * 80)
    print("VIEW SENSITIVITY - Base vs Variations")
    print("=" * 80)

    base_result = black_litterman_optimization(tickers=tickers, views=base_views)

    for variant in VIEW_VARIATIONS:
        variant_views = cast(List[Dict[str, Any]], variant["views"])
        variant_result = black_litterman_optimization(tickers=tickers, views=variant_views)

        comparison = pd.DataFrame(
            {
                "Baseline": base_result["optimal_weights"],
                variant["name"]: variant_result["optimal_weights"],
                "Delta": variant_result["optimal_weights"]
                - base_result["optimal_weights"],
            }
        )
        print(f"\n--- {variant['name']} ---")
        print(comparison.to_string(float_format=lambda x: f"{x:7.2%}"))

        plot_path = REPORT_DIR / f"view_shift_{slugify(variant['name'])}.png"
        comparison[["Baseline", variant["name"]]].plot(kind="bar", figsize=(10, 5))
        plt.title(f"View Sensitivity: {variant['name']}")
        plt.ylabel("Weight")
        plt.tight_layout()
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"Saved sensitivity chart: {plot_path}")


def main() -> None:
    summary_table = analyze_scenarios()

    summary_csv = REPORT_DIR / "scenario_summary.csv"
    summary_table.to_csv(summary_csv, index=False)
    print("\nScenario summary saved to:", summary_csv)
    print(summary_table.to_string(index=False, float_format=lambda x: f"{x:7.2%}"))

    # View sensitivity analysis on tech basket
    base_views = [
        {"ticker": "AAPL", "return": 0.15, "confidence": 0.7},
        {"ticker": "MSFT", "return": 0.13, "confidence": 0.7},
        {"ticker": "GOOGL", "return": 0.11, "confidence": 0.6},
    ]
    analyze_view_sensitivity(base_views)


if __name__ == "__main__":
    main()

