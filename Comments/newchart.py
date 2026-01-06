import json
import os
from collections import Counter
import matplotlib.pyplot as plt

# -------------------------------
# MASAÜSTÜ JSON YOLU
# -------------------------------
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
OUTPUT_FILE = os.path.join(DESKTOP, "llm_review_analysis_dynamic.json")

# -------------------------------
# JSON OKU
# -------------------------------
with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

results = data["results"]

# -------------------------------
# COMMENT_ID BAZLI SAYIM
# -------------------------------
label_by_comment_id = {}

for item in results:
    cid = item.get("comment_id")
    label = item.get("label")

    if cid not in label_by_comment_id:
        label_by_comment_id[cid] = label

labels = list(label_by_comment_id.values())
label_counts = Counter(labels)
total_comments = len(label_by_comment_id)

# -------------------------------
# PASTA GRAFİĞİ (PROFESYONEL)
# -------------------------------
plt.figure(figsize=(6, 6))

plt.pie(
    label_counts.values(),
    labels=label_counts.keys(),
    autopct="%1.1f%%",
    startangle=90
)

plt.title(
    "LLM Review Classification Distribution\n"
    "(Human / Uncertain / Bot)",
    fontsize=12
)

# -------------------------------
# SAĞ ÜST BİLGİ KUTUSU
# -------------------------------
info_text = (
    f"Total comments: {total_comments}\n"
    f"Human: {label_counts.get('human', 0)}\n"
    f"Uncertain: {label_counts.get('uncertain', 0)}\n"
    f"Bot: {label_counts.get('bot', 0)}\n\n"
    f"Model: llama3:8b\n"
    f"Bot ≥ 0.80\n"
    f"Uncertain 0.40–0.79\n"
    f"Human < 0.40"
)

plt.text(
    1.05, 0.95,
    info_text,
    transform=plt.gca().transAxes,
    fontsize=9,
    verticalalignment="top",
    bbox=dict(boxstyle="round", alpha=0.3)
)

# -------------------------------
# KAYDET (RAPOR KALİTESİ)
# -------------------------------
plt.savefig(
    os.path.join(DESKTOP, "llm_classification_pie.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()
