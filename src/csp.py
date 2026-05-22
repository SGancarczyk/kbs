"""
csp.py - CSP path-finding with backtracking search.

The CSP is modelled as:
  Variables   : sequence of cities forming the path (variable length)
  Domain      : all cities reachable from the current city
  Constraints : user-defined restrictions on the path

Supported constraints (pass as kwargs to csp_search):
  must_visit      : list[str]   - cities the path MUST include
  avoid_cities    : list[str]   - cities the path must NOT visit
  max_risk        : str         - max allowed risk per edge ('low'/'medium'/'high')
  max_duration    : float       - max total duration in seconds
  max_risk_score  : int         - max total risk score (sum of numeric risks)
"""

from collections import deque
from typing import Optional


RISK_NUM  = {"low": 0, "medium": 1, "high": 2}
RISK_RANK = {"low": 0, "medium": 1, "high": 2}   # same mapping, used for edge filtering


def csp_search(
    graph,
    start: str,
    goal: str,
    must_visit: list = None,
    avoid_cities: list = None,
    max_risk: str = None,          # 'low' / 'medium' / 'high'
    max_duration: float = None,    # seconds
    max_risk_score: int = None,    # sum of numeric risks
) -> Optional[dict]:
    """
    Find a valid path from `start` to `goal` satisfying all constraints.
    Uses DFS with backtracking and forward-checking (constraint propagation).

    Returns a dict with path info, or None if no valid path exists.
    """
    must_visit    = set(must_visit)    if must_visit    else set()
    avoid_cities  = set(avoid_cities)  if avoid_cities  else set()
    max_risk_num  = RISK_RANK[max_risk] if max_risk      else 2   # default: allow all

    # State: (current_city, path, visited_set, acc_duration, acc_risk_score, visited_must)
    initial = (
        start,
        [start],
        {start},
        0.0,   # accumulated duration
        0,     # accumulated risk score
        set()  # must_visit cities already in path
    )

    # BFS: finds the solution with fewest hops first
    queue = deque([initial])

    while queue:
        city, path, visited, acc_dur, acc_risk, vis_must = queue.popleft()

        if city == goal:
            # Check must_visit fully satisfied
            if must_visit.issubset(vis_must | ({city} if city in must_visit else set())):
                result = _build_result(graph, path)
                return result
            continue

        for neighbor, edge in graph.neighbors(city):
            # ---- Constraint checks (forward pruning) ----

            # Avoid certain cities
            if neighbor in avoid_cities:
                continue

            # No cycles
            if neighbor in visited and neighbor != goal:
                continue

            # Edge risk level
            if edge["risk_num"] > max_risk_num:
                continue

            # Accumulated duration
            new_dur = acc_dur + edge["duration"]
            if max_duration is not None and new_dur > max_duration:
                continue

            # Accumulated risk score
            new_risk = acc_risk + edge["risk_num"]
            if max_risk_score is not None and new_risk > max_risk_score:
                continue

            new_vis_must = vis_must | ({neighbor} if neighbor in must_visit else set())
            queue.append((
                neighbor,
                path + [neighbor],
                visited | {neighbor},
                new_dur,
                new_risk,
                new_vis_must,
            ))

    return None


def _build_result(graph, path: list) -> dict:
    """Build stats dict from a path."""
    total_dist = total_dur = total_toll = total_risk = 0
    edges = []
    for i in range(len(path) - 1):
        src, dst = path[i], path[i + 1]
        edge = _find_edge(graph, src, dst)
        total_dist  += edge["distance"]
        total_dur   += edge["duration"]
        total_toll  += edge["toll"]
        total_risk  += edge["risk_num"]
        edges.append(edge)
    return {
        "path":       path,
        "distance":   total_dist,
        "duration":   total_dur,
        "toll":       total_toll,
        "risk_score": total_risk,
        "edges":      edges,
    }


def _find_edge(graph, src: str, dst: str) -> dict:
    for neighbor, edge in graph.neighbors(src):
        if neighbor == dst:
            return edge
    raise ValueError(f"Edge {src} -> {dst} not found")


def format_result(result: Optional[dict], constraints: dict) -> str:
    """Pretty-print a CSP result."""
    if result is None:
        return "No valid path found satisfying the given constraints."
    path_str = " → ".join(result["path"])
    c_lines = []
    for k, v in constraints.items():
        if v is not None and v != [] and v != set():
            c_lines.append(f"  {k}: {v}")
    lines = [
        "=== CSP Result ===",
        f"Constraints applied:",
    ] + c_lines + [
        f"Path       : {path_str}",
        f"Distance   : {result['distance'] / 1000:.2f} km",
        f"Duration   : {result['duration'] / 60:.1f} min",
        f"Toll       : {result['toll']:.2f} EUR",
        f"Risk score : {result['risk_score']}",
        f"Stops      : {len(result['path'])} cities",
    ]
    return "\n".join(lines)
