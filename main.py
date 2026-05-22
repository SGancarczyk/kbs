"""
main.py - Run all A* variants, CSP scenarios, and produce visualisations.

Usage:
    python main.py
    python main.py --start Barcelona --goal Figueres
"""

import argparse
import os
import sys

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from graph import RoadGraph
from astar import astar, format_result as astar_fmt
from csp import csp_search, format_result as csp_fmt
from visualize import draw_graph, draw_path

DATA_PATH   = os.path.join(os.path.dirname(__file__), "data", "routes.json")
OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def sep(title=""):
    print("\n" + "=" * 60)
    if title:
        print(f"  {title}")
        print("=" * 60)


def run_astar_demo(graph, start, goal):
    sep(f"A* — {start}  →  {goal}")

    modes = ["distance", "duration", "toll", "risk", "combined"]
    results = {}

    for mode in modes:
        result = astar(graph, start, goal, mode)
        results[mode] = result
        print(f"\n--- {mode.upper()} ---")
        print(astar_fmt(result, mode))

        fname = f"astar_{mode}_{start.replace(' ', '_')}_{goal.replace(' ', '_')}.png"
        draw_path(graph, result,
                  title=f"A* {mode.capitalize()} — {start} → {goal}",
                  save_path=os.path.join(OUTPUT_DIR, fname))

    return results


def run_csp_demo(graph, start, goal):
    sep(f"CSP — {start}  →  {goal}")

    scenarios = [
        {
            "label": "Must pass through Girona",
            "constraints": {"must_visit": ["Girona"]},
        },
        {
            "label": "Avoid Barcelona and Granollers",
            "constraints": {"avoid_cities": ["Barcelona", "Granollers"]},
        },
        {
            "label": "No high-risk roads",
            "constraints": {"max_risk": "medium"},
        },
        {
            "label": "Max duration 3 hours (10800 s)",
            "constraints": {"max_duration": 10800},
        },
        {
            "label": "Max risk score 2",
            "constraints": {"max_risk_score": 2},
        },
        {
            "label": "Combined: must visit Vic, avoid Granollers, max_risk medium, max_duration 14400s",
            "constraints": {
                "must_visit": ["Vic"],
                "avoid_cities": ["Granollers"],
                "max_risk": "medium",
                "max_duration": 14400,
            },
        },
    ]

    for i, s in enumerate(scenarios, 1):
        print(f"\n--- Scenario {i}: {s['label']} ---")
        result = csp_search(graph, start, goal, **s["constraints"])
        print(csp_fmt(result, s["constraints"]))

        fname = f"csp_s{i}_{start.replace(' ', '_')}_{goal.replace(' ', '_')}.png"
        draw_path(graph, result,
                  title=f"CSP Scenario {i}: {s['label']}",
                  save_path=os.path.join(OUTPUT_DIR, fname))


def main():
    parser = argparse.ArgumentParser(description="CA5 Search Algorithms")
    parser.add_argument("--start", default="Barcelona")
    parser.add_argument("--goal",  default="Figueres")
    args = parser.parse_args()

    graph = RoadGraph(DATA_PATH)

    print(f"Graph loaded: {len(graph.cities)} cities, "
          f"{sum(len(v) for v in graph.adj.values())} directed connections")

    # Draw full network
    draw_graph(graph,
               title="Catalunya Road Network",
               save_path=os.path.join(OUTPUT_DIR, "network_full.png"))
    print("Full network map saved.")

    # A* demos
    run_astar_demo(graph, args.start, args.goal)

    # Extra A* pair to show variety
    if args.start != "Lleida" or args.goal != "Girona":
        run_astar_demo(graph, "Lleida", "Girona")

    # CSP demos
    run_csp_demo(graph, args.start, args.goal)

    sep("Done")
    print(f"All output saved to: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
