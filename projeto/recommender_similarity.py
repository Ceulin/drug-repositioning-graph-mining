import pandas as pd
import numpy as np
from pathlib import Path

# ---- Paths ----
DATA = Path(r"..\data")  # dados estão em ..\data
OUT  = Path(".")         # salvar outputs na pasta projeto

# ---- Load ----
diseases = pd.read_csv(DATA / "diseases.csv", sep=";", encoding="utf-8-sig")
rel      = pd.read_csv(DATA / "relationship.csv", sep=";", encoding="utf-8-sig")

# ---- Clean ----
diseases.columns = [c.strip() for c in diseases.columns]
rel.columns      = [c.strip() for c in rel.columns]

diseases["No."] = pd.to_numeric(diseases["No."], errors="coerce")
diseases["Disease Id"] = pd.to_numeric(diseases["Disease Id"], errors="coerce")
diseases["Name"] = diseases["Name"].astype(str).str.strip()
diseases["DiseaseFamilyId"] = diseases["Disease Id"].fillna(0).astype(int)

rel["Disease ID"] = pd.to_numeric(rel["Disease ID"], errors="coerce")
rel = rel.dropna(subset=["Disease ID"]).copy()
rel["DiseaseFamilyId"] = rel["Disease ID"].astype(int)

rel["Drug Name"] = (rel["Drug Name"].astype(str)
                    .str.replace("\xa0", " ", regex=False)
                    .str.strip())

rel["Rank"] = pd.to_numeric(rel.get("Rank"), errors="coerce")
rel["Reviews"] = pd.to_numeric(rel.get("Reviews"), errors="coerce").fillna(0)
rel["FDA Approved"] = rel.get("FDA Approved", "").astype(str).str.strip().str.lower()

# ---- Weight (same spirit as your Gephi weight, but safe) ----
# If Rank is missing, use median rank. If Reviews=0, log1p(0)=0 => weight can become 0.
# We'll clip to a small epsilon to avoid zeros breaking things.
rank_fill = rel["Rank"].median(skipna=True)
w = rel["Rank"].fillna(rank_fill) * np.log1p(rel["Reviews"])
w = np.where(rel["FDA Approved"].eq("yes"), w * 1.1, w)
w = np.clip(w, 0.001, None)  # avoid 0 weights
rel["w"] = w.astype(float)

# ---- DiseaseFamily labels ----
# Use first disease name as label for the family
family_label = (diseases.groupby("DiseaseFamilyId")["Name"]
                .first()
                .to_dict())

def df_label(dfid: int) -> str:
    return family_label.get(dfid, f"DiseaseFamily {dfid}")

# ---- Build disease-drug matrix ----
# rows: disease families, cols: drugs
df_ids = sorted(rel["DiseaseFamilyId"].unique())
drugs  = sorted(rel["Drug Name"].str.lower().unique())

mat = pd.DataFrame(0.0, index=df_ids, columns=drugs)

# Use max weight per (disease, drug)
tmp = rel.copy()
tmp["drug"] = tmp["Drug Name"].str.lower()
agg = tmp.groupby(["DiseaseFamilyId", "drug"])["w"].max().reset_index()

for _, r in agg.iterrows():
    mat.loc[int(r["DiseaseFamilyId"]), r["drug"]] = float(r["w"])

# ---- Cosine similarity between diseases ----
X = mat.values
norms = np.linalg.norm(X, axis=1, keepdims=True)
norms[norms == 0] = 1.0
Xn = X / norms
sim = Xn @ Xn.T  # cosine
sim_df = pd.DataFrame(sim, index=mat.index, columns=mat.index)

# Save similarity matrix (optional)
sim_df.to_csv(OUT / "disease_similarity_matrix.csv", encoding="utf-8")

def recommend_for_disease(dfid: int, neighbor_k=5, topn=10):
    # Similar diseases
    sims = sim_df.loc[dfid].drop(dfid).sort_values(ascending=False)
    neighbors = sims.head(neighbor_k)

    # Score drugs by neighbor similarity-weighted sum
    scores = mat.loc[neighbors.index].T.dot(neighbors.values)

    # Remove drugs already used by target disease
    already = set(mat.columns[mat.loc[dfid] > 0])
    scores = scores.drop(labels=list(already), errors="ignore")

    # Return top recommendations
    out = scores.sort_values(ascending=False).head(topn)
    return neighbors, out

# ---- Generate recommendations for all diseases ----
rows = []
for dfid in df_ids:
    neighbors, recs = recommend_for_disease(dfid, neighbor_k=5, topn=10)
    top_neighbors_str = "; ".join([f"{int(n)}:{df_label(int(n))}({neighbors.loc[n]:.3f})" for n in neighbors.index[:3]])

    for drug, score in recs.items():
        rows.append({
            "DiseaseFamilyId": int(dfid),
            "DiseaseFamilyName": df_label(int(dfid)),
            "RecommendedDrug": drug,
            "Score": float(score),
            "TopNeighbors": top_neighbors_str
        })

out_df = pd.DataFrame(rows).sort_values(["DiseaseFamilyId", "Score"], ascending=[True, False])
out_df.to_csv(OUT / "recommendations_top10.csv", index=False, encoding="utf-8")

# ---- Print a small sample to terminal ----
print("Saved:")
print(" - disease_similarity_matrix.csv")
print(" - recommendations_top10.csv")
print("\nSample (first disease family):")
first_dfid = df_ids[0]
sample = out_df[out_df["DiseaseFamilyId"] == first_dfid].head(10)
print(sample.to_string(index=False))
