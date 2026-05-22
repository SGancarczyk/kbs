# CA5 – Search Algorithms
## GIA04 – Knowledge-based systems

Route-planning on a directed road graph of Catalonia using **A\*** and **CSP** algorithms.

---

## Requirements

- Python **3.10+**
- Libraries:
  ```
  pip install networkx matplotlib
  ```

---

## Project Structure

```
ca5_search/
├── main.py              # Entry point – runs all demos and saves visualisations
├── data/
│   └── routes.json      # Road network dataset (22 cities, 143 connections)
├── src/
│   ├── graph.py         # RoadGraph class: loads JSON, provides heuristics
│   ├── astar.py         # A* search (distance / duration / toll / risk / combined)
│   ├── csp.py           # CSP search with backtracking + BFS
│   └── visualize.py     # NetworkX + Matplotlib visualisations
└── output/              # Auto-created – all PNG images saved here
```

---

## How to Run
```
python main.py
```
All output images are saved to the `output/` folder.

---

## A* Modes

| Mode       | Optimises          | Heuristic                                      |
|------------|--------------------|------------------------------------------------|
| distance   | Road distance (m)  | Haversine straight-line distance               |
| duration   | Travel time (s)    | Haversine distance ÷ max speed (130 km/h)      |
| toll       | Toll fees (€)      | 0 (admissible lower bound)                     |
| risk       | Risk score (0-2)   | 0 (admissible lower bound)                     |
| combined   | Weighted cost      | Weighted combination of distance + duration    |

### Custom cost function (combined mode)

```
cost(edge) = 0.40 × (distance_km) + 0.40 × (duration_min) + 0.10 × (toll_eur) + 0.10 × (risk_num)
```

Rationale:
- **Distance (40%)** and **duration (40%)** are the primary travel factors.
- **Toll (10%)** penalises expensive roads mildly.
- **Risk (10%)** penalises dangerous roads mildly.

---

## CSP Constraints

| Constraint       | Type            | Description                                      |
|------------------|-----------------|--------------------------------------------------|
| `must_visit`     | `list[str]`     | Cities that MUST appear on the path              |
| `avoid_cities`   | `list[str]`     | Cities that must NOT appear on the path          |
| `max_risk`       | `str`           | Maximum risk per edge: `'low'`/`'medium'`/`'high'` |
| `max_duration`   | `float`         | Maximum total duration in seconds                |
| `max_risk_score` | `int`           | Maximum total risk score (sum of numeric risks)  |

The CSP uses **BFS with forward checking**: constraints are tested before expanding each node, pruning invalid branches early.

---

## Authors
Stanislaw Gancarczyk
