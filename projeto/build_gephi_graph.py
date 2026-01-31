import pandas as pd
import numpy as np
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "data"

# --- Load ---
diseases = pd.read_csv(BASE / "diseases.csv", sep=";", encoding="utf-8-sig")
genes    = pd.read_csv(BASE / "genes.csv",    sep=";", encoding="utf-8-sig")
rel      = pd.read_csv(BASE / "relationship.csv", sep=";", encoding="utf-8-sig")

# --- Clean columns ---
diseases.columns = [c.strip() for c in diseases.columns]
genes.columns    = [c.strip() for c in genes.columns]
rel.columns      = [c.strip() for c in rel.columns]

# --- Normalize diseases ---
diseases["No."] = pd.to_numeric(diseases["No."], errors="coerce")
diseases["No."] = diseases["No."].astype("Int64")
diseases["Disease Id"] = pd.to_numeric(diseases["Disease Id"], errors="coerce").astype("Int64")
diseases["Name"] = diseases["Name"].astype(str).str.strip()
diseases["DiseaseFamilyId"] = diseases["Disease Id"].fillna(0).astype(int)

# --- Normalize relationship ---
rel["Disease ID"] = pd.to_numeric(rel["Disease ID"], errors="coerce").astype("Int64")
rel = rel.dropna(subset=["Disease ID"])
rel["DiseaseFamilyId"] = rel["Disease ID"].astype(int)
rel["Drug Name"] = rel["Drug Name"].astype(str).str.replace("\xa0", " ", regex=False).str.strip()

def slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^a-z0-9_]+", "", s)
    return s[:80] if len(s) > 80 else s

rel["DrugId"] = rel["Drug Name"].apply(lambda x: f"DR_{slug(x)}")

# --- Normalize genes ---
genes["Disease Id"] = pd.to_numeric(genes["Disease Id"], errors="coerce").astype("Int64")
genes = genes.dropna(subset=["Disease Id"])
genes["DiseaseInstanceNo"] = genes["Disease Id"].astype(int)
genes["Gene Name"] = genes["Gene Name"].astype(str).str.strip()
genes["GeneId"] = genes["Gene Name"].apply(lambda x: f"GN_{slug(x)}")

# --- Nodes ---
family_ids = sorted(set(diseases["DiseaseFamilyId"].unique()).union(set(rel["DiseaseFamilyId"].unique())))
family_nodes = pd.DataFrame({
    "Id": [f"DF_{i}" for i in family_ids],
    "Label": [
        diseases.loc[diseases["DiseaseFamilyId"] == i, "Name"].iloc[0]
        if (diseases["DiseaseFamilyId"] == i).any() else f"DiseaseFamily {i}"
        for i in family_ids
    ],
    "Type": ["DiseaseFamily"] * len(family_ids),
})

instance_nodes = diseases.dropna(subset=["No."]).copy()
instance_nodes["Id"] = instance_nodes["No."].astype(int).apply(lambda x: f"DI_{x}")
instance_nodes["Label"] = instance_nodes["Name"]
instance_nodes["Type"] = "DiseaseInstance"
instance_nodes = instance_nodes[["Id", "Label", "Type", "DiseaseFamilyId"]]

drug_nodes = rel[["DrugId", "Drug Name"]].drop_duplicates().rename(columns={"DrugId": "Id", "Drug Name": "Label"})
drug_nodes["Type"] = "Drug"

gene_nodes = genes[["GeneId", "Gene Name"]].drop_duplicates().rename(columns={"GeneId": "Id", "Gene Name": "Label"})
gene_nodes["Type"] = "Gene"

nodes = pd.concat(
    [
        family_nodes[["Id", "Label", "Type"]],
        instance_nodes[["Id", "Label", "Type"]],
        drug_nodes[["Id", "Label", "Type"]],
        gene_nodes[["Id", "Label", "Type"]],
    ],
    ignore_index=True
).drop_duplicates(subset=["Id"])

# --- Edges ---
edges = []

# DiseaseInstance -> DiseaseFamily
inst2fam = instance_nodes.copy()
inst2fam["Source"] = inst2fam["Id"]
inst2fam["Target"] = inst2fam["DiseaseFamilyId"].apply(lambda x: f"DF_{int(x)}")
inst2fam["Type"] = "Directed"
inst2fam["Label"] = "belongs_to"
inst2fam["Weight"] = 1.0
edges.append(inst2fam[["Source","Target","Type","Label","Weight"]])

# DiseaseFamily -> Drug (weighted)
rel_edges = rel.copy()
rel_edges["Source"] = rel_edges["DiseaseFamilyId"].apply(lambda x: f"DF_{int(x)}")
rel_edges["Target"] = rel_edges["DrugId"]
rel_edges["Type"] = "Directed"
rel_edges["Label"] = "treated_with"
rel_edges["Rank"] = pd.to_numeric(rel_edges.get("Rank"), errors="coerce")
rel_edges["Reviews"] = pd.to_numeric(rel_edges.get("Reviews"), errors="coerce").fillna(0)
rel_edges["FDA Approved"] = rel_edges.get("FDA Approved", "").astype(str).str.strip().str.lower()

w = rel_edges["Rank"].fillna(rel_edges["Rank"].median()) * np.log1p(rel_edges["Reviews"])
w = w.fillna(1.0)
w = np.where(rel_edges["FDA Approved"].eq("yes"), w * 1.1, w)
rel_edges["Weight"] = w.astype(float)

edges.append(rel_edges[["Source","Target","Type","Label","Weight"]])

# DiseaseInstance -> Gene
gene_edges = genes.copy()
gene_edges["Source"] = gene_edges["DiseaseInstanceNo"].apply(lambda x: f"DI_{int(x)}")
gene_edges["Target"] = gene_edges["GeneId"]
gene_edges["Type"] = "Directed"
gene_edges["Label"] = "associated_with"
gene_edges["Weight"] = 1.0
edges.append(gene_edges[["Source","Target","Type","Label","Weight"]])

edges_df = pd.concat(edges, ignore_index=True)

# --- Save (full graph) ---
nodes.to_csv("gephi_nodes.csv", index=False, encoding="utf-8")
edges_df.to_csv("gephi_edges.csv", index=False, encoding="utf-8")

# --- Save (light graph: only DiseaseFamily-Drug) ---
light_nodes = pd.concat(
    [family_nodes[["Id","Label","Type"]], drug_nodes[["Id","Label","Type"]]],
    ignore_index=True
).drop_duplicates("Id")

light_edges = rel_edges[["Source","Target","Type","Label","Weight"]].copy()

light_nodes.to_csv("gephi_nodes_family_drug.csv", index=False, encoding="utf-8")
light_edges.to_csv("gephi_edges_family_drug.csv", index=False, encoding="utf-8")

print("Done!")
print("Generated files:")
print(" - gephi_nodes.csv")
print(" - gephi_edges.csv")
print(" - gephi_nodes_family_drug.csv")
print(" - gephi_edges_family_drug.csv")
