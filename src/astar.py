"""
astar.py - A* search with multiple cost/heuristic modes.

Modes
-----
- 'distance'  : minimise total road distance (meters)
- 'duration'  : minimise total travel time  (seconds)
- 'toll'      : minimise total toll fees    (EUR)
- 'risk'      : minimise total risk score   (low=0, medium=1, high=2)
- 'combined'  : minimise custom weighted cost function
"""

import heapq
from typing import Optional


# Risk numeric mapping
RISK_NUM = {"low": 0, "medium": 1, "high": 2}


def _edge_cost(edge: dict, mode: str) -> float:
    if mode == "distance":
        return edge["distance"]
    elif mode == "duration":
        return edge["duration"]
    elif mode == "toll":
        return edge["toll"]
    elif mode == "risk":
        return edge["risk_num"]
    elif mode == "combined":
        # Custom weighted cost:
        #   40% distance (normalised to km)
        #   40% duration (normalised to minutes)
        #   10% toll (EUR, already small numbers)
        #   10% risk (0-2)
        d  = edge["distance"] / 1_000          # km
        t  = edge["duration"] / 60             # minutes
        f  = edge["toll"]                      # EUR
        r  = edge["risk_num"]                  # 0-2
        return 0.40 * d + 0.40 * t + 0.10 * f + 0.10 * r
    else:
        raise ValueError(f"Unknown mode: {mode}")


def _heuristic(graph, city: str, goal: str, mode: str) -> float:
    if mode == "distance":
        return graph.h_distance(city, goal)
    elif mode == "duration":
        return graph.h_duration(city, goal)
    elif mode == "toll":
        return graph.h_toll(city, goal)
    elif mode == "risk":
        return graph.h_risk(city, goal)
    elif mode == "combined":
        return graph.h_combined(city, goal)
    else:
        raise ValueError(f"Unknown mode: {mode}")


def astar(graph, start: str, goal: str, mode: str = "distance") -> Optional[dict]:
    """
    Run A* from `start` to `goal` optimising for `mode`.

    Returns a dict with:
        path       : list of city names
        cost       : total accumulated cost
        distance   : total distance in meters
        duration   : total duration in seconds
        toll       : total toll in EUR
        risk_score : total risk score (sum of numeric risks)
        edges      : list of edge dicts along the path
    Returns None if no path exists.
    """
    # Priority queue: (f, g, city, path_so_far, accumulated_stats)
    h0 = _heuristic(graph, start, goal, mode)
    heap = [(h0, 0.0, start, [start], {"distance": 0, "duration": 0, "toll": 0.0, "risk_score": 0, "edges": []})]
    visited = {}  # city -> best g seen

    while heap:
        f, g, city, path, stats = heapq.heappop(heap)

        if city == goal:
            return {
                "path": path,
                "cost": g,
                "distance": stats["distance"],
                "duration": stats["duration"],
                "toll": stats["toll"],
                "risk_score": stats["risk_score"],
                "edges": stats["edges"],
            }

        if city in visited and visited[city] <= g:
            continue
        visited[city] = g

        for neighbor, edge in graph.neighbors(city):
            edge_g = _edge_cost(edge, mode)
            new_g = g + edge_g
            if neighbor in visited and visited[neighbor] <= new_g:
                continue
            h = _heuristic(graph, neighbor, goal, mode)
            new_f = new_g + h
            new_stats = {
                "distance":   stats["distance"]   + edge["distance"],
                "duration":   stats["duration"]   + edge["duration"],
                "toll":       stats["toll"]        + edge["toll"],
                "risk_score": stats["risk_score"] + edge["risk_num"],
                "edges":      stats["edges"]       + [edge],
            }
            heapq.heappush(heap, (new_f, new_g, neighbor, path + [neighbor], new_stats))

    return None  # no path found


def format_result(result: Optional[dict], mode: str) -> str:
    """Pretty-print a result dict."""
    if result is None:
        return "No path found."
    path_str = " → ".join(result["path"])
    lines = [
        f"Mode       : {mode}",
        f"Path       : {path_str}",
        f"Cost       : {result['cost']:.2f}",
        f"Distance   : {result['distance'] / 1000:.2f} km",
        f"Duration   : {result['duration'] / 60:.1f} min",
        f"Toll       : {result['toll']:.2f} EUR",
        f"Risk score : {result['risk_score']} (sum of low=0/medium=1/high=2)",
        f"Stops      : {len(result['path'])} cities",
    ]
    return "\n".join(lines)
