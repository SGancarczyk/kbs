"""
graph.py - Load and represent the road network from JSON.
"""

import json
import math


RISK_ORDER = {"low": 0, "medium": 1, "high": 2}


def haversine(lat1, lon1, lat2, lon2):
    """Straight-line distance in meters between two geographic points."""
    R = 6_371_000  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


class RoadGraph:
    """Directed road graph loaded from JSON."""

    def __init__(self, json_path: str):
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # City info: name -> {lat, lon, ...}
        self.cities = {}
        for c in data["cities"]:
            self.cities[c["name"]] = {
                "latitude": c["latitude"],
                "longitude": c["longitude"],
                "address": c.get("address", ""),
            }

        # Adjacency list: city -> list of (neighbor, edge_dict)
        self.adj = {name: [] for name in self.cities}

        for conn in data["connections"]:
            src, dst = conn["from"], conn["to"]
            edge = {
                "distance": conn["distance"],          # meters
                "duration": conn["duration"],           # seconds
                "toll": conn["toll_fee_eur"],           # EUR
                "risk": conn["risk"],                   # low/medium/high
                "risk_num": RISK_ORDER[conn["risk"]],   # 0/1/2
                "road_type": conn["road_type"],
            }
            self.adj[src].append((dst, edge))

    # ------------------------------------------------------------------
    # Heuristics for A*
    # ------------------------------------------------------------------

    def h_distance(self, city: str, goal: str) -> float:
        """Straight-line distance heuristic (admissible for distance A*)."""
        c1, c2 = self.cities[city], self.cities[goal]
        return haversine(c1["latitude"], c1["longitude"], c2["latitude"], c2["longitude"])

    def h_duration(self, city: str, goal: str) -> float:
        """
        Time heuristic: assume max speed 130 km/h on highways.
        h = straight_line_distance / 36.11 (m/s)  → admissible lower bound.
        """
        dist = self.h_distance(city, goal)
        max_speed_ms = 130_000 / 3600  # ~36.11 m/s
        return dist / max_speed_ms

    def h_toll(self, city: str, goal: str) -> float:
        """Toll heuristic: 0 is admissible (tolls can always be 0)."""
        return 0.0

    def h_risk(self, city: str, goal: str) -> float:
        """Risk heuristic: 0 is admissible (risk can always be 0)."""
        return 0.0

    def h_combined(self, city: str, goal: str) -> float:
        """
        Combined heuristic for the custom cost function.
        Uses a weighted sum of the individual heuristics, scaled to be admissible.
        Weights: distance 40%, duration 40%, toll 10%, risk 10%.
        """
        dist_h = self.h_distance(city, goal) / 1_000          # normalize: km
        dur_h  = self.h_duration(city, goal) / 60             # normalize: minutes
        toll_h = 0.0
        risk_h = 0.0
        return 0.40 * dist_h + 0.40 * dur_h + 0.10 * toll_h + 0.10 * risk_h

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def neighbors(self, city: str):
        return self.adj.get(city, [])

    def city_names(self):
        return list(self.cities.keys())
