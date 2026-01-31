import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

# Data
edges = [
    ("Crohn Disease", "Methotrexate"),
    ("Crohn Disease", "Etanercept"),
    ("Crohn Disease", "Prednisone"),
    ("Crohn Disease", "Clobetasol"),
    ("Crohn Disease", "Triamcinolone"),
    ("Psoriasis", "Sulfasalazine"),
    ("Psoriasis", "Certolizumab"),
    ("Psoriasis", "Hydroxychloroquine"),
    ("Psoriasis", "Enbrel"),
    ("Lupus", "Etanercept"),
    ("Lupus", "Adalimumab"),
    ("Lupus", "Humira"),
    ("Lupus", "Enbrel"),
    ("Lupus", "Methotrexate"),
]

diseases = {"Crohn Disease", "Psoriasis", "Lupus"}

# Build graph
G = nx.Graph()
G.add_edges_from(edges)

# Node properties
node_colors = []
node_sizes = []

for node in G.nodes():
    if node in diseases:
        node_colors.append("#E69F00")  # orange
        node_sizes.append(2800)
    else:
        node_colors.append("#56B4E9")  # blue
        node_sizes.append(1200 + 600 * G.degree(node))

# Layout
pos = nx.spring_layout(G, seed=42, k=1.2, iterations=100)

# Plot
plt.figure(figsize=(10, 8))
nx.draw_networkx_edges(G, pos, width=1.5, alpha=0.7)
nx.draw_networkx_nodes(
    G, pos,
    node_color=node_colors,
    node_size=node_sizes,
    edgecolors="black",
    linewidths=0.8
)

nx.draw_networkx_labels(
    G, pos,
    font_size=10,
    font_weight="bold"
)

plt.title(
    "Bipartite Graph of Disease Families and Shared Drug Recommendations",
    fontsize=13
)

plt.axis("off")
plt.tight_layout()
plt.savefig("figure_disease_drug_bipartite_refined.png", dpi=300)
plt.show()
