import pandas as pd
from pathlib import Path

# -----------------------------
# Paths
# -----------------------------
BASE = Path(__file__).resolve().parent
REC_FILE = BASE / "recommendations_top10.csv"
OUT_FILE = BASE / "drug_molecule_map.csv"

# -----------------------------
# Load Top-10 recommendations
# -----------------------------
rec = pd.read_csv(REC_FILE, encoding="utf-8-sig")

# keep only informative recommendations
rec = rec[rec["Score"] > 0].copy()

# normalize drug names
rec["drug"] = (
    rec["RecommendedDrug"]
    .astype(str)
    .str.strip()
    .str.lower()
)

unique_drugs = sorted(rec["drug"].unique())

print(f"Found {len(unique_drugs)} unique drugs with Score > 0")

# -----------------------------
# Molecular knowledge base
# (curated, explicit, explainable)
# -----------------------------
MOLECULE_MAP = {
    # TNF-alpha inhibitors
    "etanercept": ("etanercept", "TNF_ALPHA_INHIBITOR"),
    "enbrel": ("etanercept", "TNF_ALPHA_INHIBITOR"),
    "adalimumab": ("adalimumab", "TNF_ALPHA_INHIBITOR"),
    "humira": ("adalimumab", "TNF_ALPHA_INHIBITOR"),
    "infliximab": ("infliximab", "TNF_ALPHA_INHIBITOR"),
    "remicade": ("infliximab", "TNF_ALPHA_INHIBITOR"),
    "certolizumab": ("certolizumab", "TNF_ALPHA_INHIBITOR"),
    "cimzia": ("certolizumab", "TNF_ALPHA_INHIBITOR"),

    # Interleukin inhibitors
    "ustekinumab": ("ustekinumab", "IL12_23_INHIBITOR"),
    "stelara": ("ustekinumab", "IL12_23_INHIBITOR"),

    # Corticosteroids
    "prednisone": ("prednisone", "CORTICOSTEROID"),
    "triamcinolone": ("triamcinolone", "CORTICOSTEROID"),
    "clobetasol": ("clobetasol", "CORTICOSTEROID"),
    "mometasone": ("mometasone", "CORTICOSTEROID"),
    "betamethasone / calcipotriene": ("betamethasone", "CORTICOSTEROID"),

    # Immunosuppressants / modulators
    "methotrexate": ("methotrexate", "ANTIMETABOLITE_IMMUNOSUPPRESSANT"),
    "hydroxychloroquine": ("hydroxychloroquine", "IMMUNOMODULATOR"),
    "plaquenil": ("hydroxychloroquine", "IMMUNOMODULATOR"),

    # B-cell / other biologics
    "rituximab": ("rituximab", "CD20_MONOCLONAL_ANTIBODY"),
    "belimumab": ("belimumab", "BLyS_INHIBITOR"),
    "benlysta": ("belimumab", "BLyS_INHIBITOR"),
}

# --- IBD / autoimmune ---
MOLECULE_MAP.update({
    "azathioprine": ("azathioprine", "IMMUNOSUPPRESSANT"),
    "mesalamine": ("mesalamine", "AMINOSALICYLATE"),
    "sulfasalazine": ("sulfasalazine", "AMINOSALICYLATE_DMARD"),
    "rifaximin": ("rifaximin", "ANTIBIOTIC_GUT"),
    "vedolizumab": ("vedolizumab", "INTEGRIN_INHIBITOR"),
    "entyvio": ("vedolizumab", "INTEGRIN_INHIBITOR"),
    "cholestyramine": ("cholestyramine", "BILE_ACID_SEQUESTRANT"),
    "clobex": ("clobetasol", "CORTICOSTEROID"),
    "taclonex": ("calcipotriene", "VITD_ANALOG_CORTICOSTEROID"),
})

# --- Epilepsy / anti-seizure ---
MOLECULE_MAP.update({
    "carbamazepine": ("carbamazepine", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "tegretol": ("carbamazepine", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "phenytoin": ("phenytoin", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "dilantin": ("phenytoin", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "lamotrigine": ("lamotrigine", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "lacosamide": ("lacosamide", "ANTIEPILEPTIC_SODIUM_CHANNEL"),
    "levetiracetam": ("levetiracetam", "ANTIEPILEPTIC_SV2A"),
    "keppra": ("levetiracetam", "ANTIEPILEPTIC_SV2A"),
    "depakote": ("valproate", "ANTIEPILEPTIC_GABA"),
    "divalproex sodium": ("valproate", "ANTIEPILEPTIC_GABA"),
})

# --- Alzheimer / cognition ---
MOLECULE_MAP.update({
    "donepezil": ("donepezil", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "aricept": ("donepezil", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "aricept odt": ("donepezil", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "rivastigmine": ("rivastigmine", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "exelon": ("rivastigmine", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "galantamine": ("galantamine", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "razadyne er": ("galantamine", "ACETYLCHOLINESTERASE_INHIBITOR"),
    "memantine": ("memantine", "NMDA_ANTAGONIST"),
    "namenda": ("memantine", "NMDA_ANTAGONIST"),
    "namenda xr": ("memantine", "NMDA_ANTAGONIST"),
    "donepezil / memantine": ("donepezil+memantine", "COMBINATION_AD"),
    "namzaric": ("donepezil+memantine", "COMBINATION_AD"),
})

# --- Parkinson ---
MOLECULE_MAP.update({
    "rasagiline": ("rasagiline", "MAO_B_INHIBITOR"),
    "azilect": ("rasagiline", "MAO_B_INHIBITOR"),
    "carbidopa / levodopa": ("levodopa", "DOPAMINE_PRECURSOR"),
    "sinemet": ("levodopa", "DOPAMINE_PRECURSOR"),
    "rytary": ("levodopa", "DOPAMINE_PRECURSOR"),
    "rotigotine": ("rotigotine", "DOPAMINE_AGONIST"),
    "neupro": ("rotigotine", "DOPAMINE_AGONIST"),
    "ropinirole": ("ropinirole", "DOPAMINE_AGONIST"),
    "amantadine": ("amantadine", "DOPAMINERGIC_MODULATOR"),
})

# --- Weight loss / metabolic ---
MOLECULE_MAP.update({
    "phentermine": ("phentermine", "APPETITE_SUPPRESSANT_SYMPATHOMIMETIC"),
    "adipex-p": ("phentermine", "APPETITE_SUPPRESSANT_SYMPATHOMIMETIC"),
    "liraglutide": ("liraglutide", "GLP1_AGONIST"),
    "saxenda": ("liraglutide", "GLP1_AGONIST"),
    "phentermine / topiramate": ("phentermine+topiramate", "COMBINATION_WEIGHT_LOSS"),
    "qsymia": ("phentermine+topiramate", "COMBINATION_WEIGHT_LOSS"),
    "lorcaserin": ("lorcaserin", "APPETITE_SUPPRESSANT_SEROTONERGIC"),
    "bupropion / naltrexone": ("bupropion+naltrexone", "COMBINATION_WEIGHT_LOSS"),
    "contrave": ("bupropion+naltrexone", "COMBINATION_WEIGHT_LOSS"),
})

MOLECULE_MAP.update({
    "carbidopa / entacapone / levodopa": ("levodopa", "DOPAMINE_PRECURSOR_COMT_INHIBITOR"),
    "diclofenac": ("diclofenac", "NSAID_COX_INHIBITOR"),
    "diethylpropion": ("diethylpropion", "APPETITE_SUPPRESSANT_SYMPATHOMIMETIC"),
})

# -----------------------------
# Build mapping table
# -----------------------------
rows = []
missing = []

for drug in unique_drugs:
    if drug in MOLECULE_MAP:
        molecule, cls = MOLECULE_MAP[drug]
    else:
        molecule, cls = drug, "UNKNOWN_CLASS"
        missing.append(drug)

    rows.append({
        "drug": drug,
        "active_molecule": molecule,
        "drug_class": cls
    })

df_map = pd.DataFrame(rows).sort_values("drug")

df_map.to_csv(OUT_FILE, index=False, encoding="utf-8")
print(f"Saved {OUT_FILE.name}")

# -----------------------------
# Report missing mappings
# -----------------------------
if missing:
    print("\n[INFO] Drugs without specific molecular mapping (assigned UNKNOWN_CLASS):")
    for d in missing:
        print(" -", d)
else:
    print("\nAll drugs were successfully mapped to a molecular class.")
