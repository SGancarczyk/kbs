"""
visualize.py - Visualise the road network and highlight solution paths.
"""

import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx


RISK_COLOR = {"low": "#27ae60", "medium": "#f39c12", "high": "#e74c3c"}
PATH_COLOR = "#2980b9"
PATH_WIDTH = 4.0
EDGE_WIDTH = 0.8
EDGE_ALPHA = 0.4
NODE_SIZE  = 600
FONT_SIZE  = 7


def _build_nx(graph):
    """Convert RoadGraph to a NetworkX DiGraph."""
    G = nx.DiGraph()
    for name, info in graph.cities.items():
        G.add_node(name, pos=(info["longitude"], info["latitude"]))
    for src in graph.adj:
        for dst, edge in graph.adj[src]:
            G.add_edge(src, dst,
                       distance=edge["distance"],
                       duration=edge["duration"],
                       toll=edge["toll"],
                       risk=edge["risk"],
                       risk_num=edge["risk_num"],
                       road_type=edge["road_type"])
    return G


def _pos(graph):
    """Return {city: (lon, lat)} position dict."""
    return {name: (info["longitude"], info["latitude"])
            for name, info in graph.cities.items()}


def draw_graph(graph, title: str = "Catalunya Road Network", save_path: str = None):
    """Draw the full network with risk-coloured edges."""
    G = _build_nx(graph)
    pos = _pos(graph)

    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_title(title, fontsize=14, fontweight="bold")

    # Draw edges grouped by risk
    for risk_level, color in RISK_COLOR.items():
        edges = [(u, v) for u, v, d in G.edges(data=True) if d["risk"] == risk_level]
        nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color=color,
                               alpha=EDGE_ALPHA, width=EDGE_WIDTH,
                               arrows=True, arrowsize=10, ax=ax,
                               connectionstyle="arc3,rad=0.05")

    nx.draw_networkx_nodes(G, pos, node_size=NODE_SIZE, node_color="#ecf0f1",
                           edgecolors="#2c3e50", linewidths=1.2, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=FONT_SIZE, font_weight="bold", ax=ax)

    # Legend
    patches = [mpatches.Patch(color=c, label=f"{r} risk")
               for r, c in RISK_COLOR.items()]
    ax.legend(handles=patches, loc="lower left", fontsize=9)

    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Saved: {save_path}")
    plt.close(fig)


def draw_path(graph, result: dict, title: str = "Path", save_path: str = None):
    """Draw the full network and highlight a solution path."""
    if result is None:
        print("No result to draw.")
        return

    G = _build_nx(graph)
    pos = _pos(graph)
    path = result["path"]
    path_edges = list(zip(path[:-1], path[1:]))
    path_set = set(path)

    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_title(title, fontsize=13, fontweight="bold")

    # Background edges
    for risk_level, color in RISK_COLOR.items():
        edges = [(u, v) for u, v, d in G.edges(data=True)
                 if d["risk"] == risk_level and (u, v) not in path_edges]
        nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color=color,
                               alpha=0.2, width=EDGE_WIDTH, arrows=True,
                               arrowsize=8, ax=ax,
                               connectionstyle="arc3,rad=0.05")

    # Path edges
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color=PATH_COLOR,
                           width=PATH_WIDTH, arrows=True, arrowsize=18, ax=ax,
                           connectionstyle="arc3,rad=0.05")

    # Nodes: highlight path nodes
    other_nodes = [n for n in G.nodes if n not in path_set]
    nx.draw_networkx_nodes(G, pos, nodelist=other_nodes,
                           node_size=NODE_SIZE, node_color="#ecf0f1",
                           edgecolors="#2c3e50", linewidths=1.0, ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=list(path_set),
                           node_size=NODE_SIZE + 200, node_color="#3498db",
                           edgecolors="#1a252f", linewidths=2.0, ax=ax)
    # Start & goal
    nx.draw_networkx_nodes(G, pos, nodelist=[path[0]],
                           node_size=NODE_SIZE + 400, node_color="#2ecc71",
                           edgecolors="#1a252f", linewidths=2.0, ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=[path[-1]],
                           node_size=NODE_SIZE + 400, node_color="#e74c3c",
                           edgecolors="#1a252f", linewidths=2.0, ax=ax)

    nx.draw_networkx_labels(G, pos, font_size=FONT_SIZE, font_weight="bold", ax=ax)

    # Stats box
    stats = (f"Distance: {result['distance']/1000:.1f} km\n"
             f"Duration: {result['duration']/60:.0f} min\n"
             f"Toll: {result['toll']:.2f} EUR\n"
             f"Risk score: {result['risk_score']}")
    ax.text(0.01, 0.99, stats, transform=ax.transAxes, fontsize=8,
            verticalalignment="top", bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

    # Legend
    patches = [
        mpatches.Patch(color="#2ecc71", label=f"Start: {path[0]}"),
        mpatches.Patch(color="#e74c3c", label=f"Goal: {path[-1]}"),
        mpatches.Patch(color=PATH_COLOR, label="Solution path"),
    ] + [mpatches.Patch(color=c, label=f"{r} risk") for r, c in RISK_COLOR.items()]
    ax.legend(handles=patches, loc="lower left", fontsize=8)

    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Saved: {save_path}")
    plt.close(fig)
