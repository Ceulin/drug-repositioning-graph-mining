import pandas as pd
import matplotlib.pyplot as plt

# Load recommendations
df = pd.read_csv("recommendations_top10.csv")

plt.figure(figsize=(6,4))
plt.hist(df["Score"], bins=30)
plt.xlabel("Recommendation Score")
plt.ylabel("Frequency")
plt.title("Distribution of Recommendation Scores")

plt.tight_layout()
plt.savefig("figure_score_distribution.png", dpi=300)
plt.show()
