import pandas as pd
from pathlib import Path
from collections import defaultdict

# -----------------------------
# Paths
# -----------------------------
BASE = Path(__file__).resolve().parent
REC_FILE = BASE / "recommendations_top10.csv"
MAP_FILE = BASE / "drug_molecule_map.csv"

# -----------------------------
# Load data
# -----------------------------
rec = pd.read_csv(REC_FILE, encoding="utf-8-sig")
map_df = pd.read_csv(MAP_FILE, encoding="utf-8-sig")

# normalize
rec = rec[rec["Score"] > 0].copy()
rec["drug"] = rec["RecommendedDrug"].str.lower().str.strip()
map_df["drug"] = map_df["drug"].str.lower().str.strip()

drug2class = dict(zip(map_df["drug"], map_df["drug_class"]))

# -----------------------------
# Build per-disease "graphs"
# -----------------------------
graphs = defaultdict(set)

for _, r in rec.iterrows():
    disease = f"Disease_{int(r['DiseaseFamilyId'])}"
    drug = f"Drug:{r['drug']}"
    cls = f"Class:{drug2class.get(r['drug'], 'UNKNOWN')}"
    graphs[disease].add((disease, drug))
    graphs[disease].add((drug, cls))
    graphs[disease].add((disease, drug, cls))

print(f"Built {len(graphs)} disease graphs")

# -----------------------------
# Count frequent patterns (mini-gSpan)
# -----------------------------
pattern_support = defaultdict(set)

for disease, patterns in graphs.items():
    for p in patterns:
        pattern_support[p].add(disease)

# -----------------------------
# Filter by minimum support
# -----------------------------
MIN_SUP = 2
frequent = {
    p: ds for p, ds in pattern_support.items()
    if len(ds) >= MIN_SUP
}

# -----------------------------
# Print results
# -----------------------------
print("\n=== Frequent Subgraph Patterns (mini-gSpan) ===")
print(f"Minimum support = {MIN_SUP}\n")

for p, ds in sorted(frequent.items(), key=lambda x: -len(x[1])):
    if len(p) == 3:
        kind = "Disease–Drug–Class"
    elif len(p) == 2:
        kind = "Edge"
    else:
        kind = "Node"
    print(f"{kind:22s} | support={len(ds):2d} | pattern={p}")

print(f"\nTotal frequent patterns: {len(frequent)}")
