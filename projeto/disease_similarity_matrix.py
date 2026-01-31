import pandas as pd
import matplotlib.pyplot as plt

# Load similarity matrix
sim = pd.read_csv("disease_similarity_matrix.csv", index_col=0)

plt.figure(figsize=(6,5))
plt.imshow(sim.values)
plt.colorbar(label="Cosine Similarity")
plt.title("Disease–Disease Similarity Matrix")
plt.xlabel("Disease Families")
plt.ylabel("Disease Families")

plt.tight_layout()
plt.savefig("figure_similarity_heatmap.png", dpi=300)
plt.show()