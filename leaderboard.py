"""Simple leaderboard tool that ranks colleagues using weighted, normalized metrics.

Run directly to see example output:
    python leaderboard.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Literal

Direction = Literal["higher_better", "lower_better"]


@dataclass(frozen=True)
class MetricConfig:
    """Configuration for a metric, including weight and directionality."""

    name: str
    direction: Direction
    weight: float


# Metric configuration (weights sum to 1.0)
METRICS: List[MetricConfig] = [
    MetricConfig("overall_calls", "higher_better", 0.15),
    MetricConfig("customer_conversion", "higher_better", 0.20),
    MetricConfig("net_conversion", "higher_better", 0.15),
    MetricConfig("registrations_conversion", "higher_better", 0.10),
    MetricConfig("quote_line_conversion", "higher_better", 0.10),
    MetricConfig("aht", "lower_better", 0.15),
    MetricConfig("general_efficiency", "higher_better", 0.15),
]


# Example colleagues with raw stats
EXAMPLE_COLLEAGUES: List[Dict[str, float]] = [
    {
        "name": "Alice",
        "overall_calls": 120,
        "customer_conversion": 21.3,
        "net_conversion": 18.0,
        "registrations_conversion": 14.5,
        "quote_line_conversion": 30.1,
        "aht": 430,
        "general_efficiency": 78,
    },
    {
        "name": "Bob",
        "overall_calls": 95,
        "customer_conversion": 24.0,
        "net_conversion": 19.8,
        "registrations_conversion": 16.0,
        "quote_line_conversion": 33.0,
        "aht": 410,
        "general_efficiency": 82,
    },
    {
        "name": "Carla",
        "overall_calls": 150,
        "customer_conversion": 18.5,
        "net_conversion": 16.5,
        "registrations_conversion": 12.4,
        "quote_line_conversion": 28.0,
        "aht": 470,
        "general_efficiency": 75,
    },
    {
        "name": "Dev",
        "overall_calls": 110,
        "customer_conversion": 20.0,
        "net_conversion": 17.4,
        "registrations_conversion": 13.8,
        "quote_line_conversion": 31.2,
        "aht": 390,
        "general_efficiency": 88,
    },
    {
        "name": "Ella",
        "overall_calls": 130,
        "customer_conversion": 23.1,
        "net_conversion": 20.5,
        "registrations_conversion": 15.2,
        "quote_line_conversion": 35.0,
        "aht": 405,
        "general_efficiency": 80,
    },
]


def clamp_score(score: float) -> float:
    """Clamp floating point rounding errors to stay within [0, 100]."""

    return max(0.0, min(100.0, score))


def normalize_metric_values(colleagues: List[Dict[str, float]], metric: MetricConfig) -> Dict[str, float]:
    """Normalize a single metric for all colleagues to a 0-100 range."""

    values = [c[metric.name] for c in colleagues]
    min_val, max_val = min(values), max(values)

    # Avoid division by zero if all values are identical by giving everyone a neutral score.
    if max_val == min_val:
        return {c["name"]: 50.0 for c in colleagues}

    normalized: Dict[str, float] = {}
    for c in colleagues:
        raw = c[metric.name]
        if metric.direction == "higher_better":
            score = 100 * (raw - min_val) / (max_val - min_val)
        else:  # "lower_better"
            score = 100 * (max_val - raw) / (max_val - min_val)
        normalized[c["name"]] = clamp_score(score)
    return normalized


def calculate_scores(
    colleagues: List[Dict[str, float]], metrics: List[MetricConfig]
) -> List[Dict[str, object]]:
    """Calculate normalized and weighted scores for every colleague."""

    # Precompute normalized scores per metric so we don't recalc repeatedly.
    normalized_by_metric = {m.name: normalize_metric_values(colleagues, m) for m in metrics}

    results = []
    for colleague in colleagues:
        breakdown: Dict[str, Dict[str, float]] = {}
        total_score = 0.0

        for metric in metrics:
            normalized_score = normalized_by_metric[metric.name][colleague["name"]]
            weighted_score = normalized_score * metric.weight
            breakdown[metric.name] = {
                "normalized": normalized_score,
                "weighted": weighted_score,
            }
            total_score += weighted_score

        results.append(
            {
                "name": colleague["name"],
                "total_score": total_score,
                "breakdown": breakdown,
            }
        )

    # Sort by descending total score for the leaderboard.
    results.sort(key=lambda r: r["total_score"], reverse=True)
    return results


def print_leaderboard(scores: List[Dict[str, object]], metrics: List[MetricConfig]) -> None:
    """Pretty-print the leaderboard with per-metric normalized scores."""

    print("Leaderboard:\n")
    for rank, entry in enumerate(scores, start=1):
        name = entry["name"]
        total = entry["total_score"]
        print(f"{rank}) {name} - {total:.1f}")

        parts = []
        breakdown: Dict[str, Dict[str, float]] = entry["breakdown"]
        for metric in metrics:
            normalized = breakdown[metric.name]["normalized"]
            # Show short metric name for readability.
            label = metric.name.replace("_", " ").title()
            parts.append(f"{label}: {normalized:5.1f}")
        print("   " + " | ".join(parts) + "\n")


def main() -> None:
    scores = calculate_scores(EXAMPLE_COLLEAGUES, METRICS)
    print_leaderboard(scores, METRICS)


if __name__ == "__main__":
    main()
