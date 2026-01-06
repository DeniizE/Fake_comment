import time
import ollama
import os
import re
import json

# -----------------------------------
# DOSYA YOLLARI
# -----------------------------------
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
INPUT_FILE = os.path.join(DESKTOP, "test_comments.txt")
OUTPUT_FILE = os.path.join(DESKTOP, "llm_review_analysis_dynamic.json")

# -----------------------------------
# YORUMLARI OKU
# -----------------------------------
comments = []
current = []

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if re.match(r"^\d+\. YORUM:", line):
            if current:
                comments.append(" ".join(current))
                current = []
        elif line and not line.startswith(("Toplam", "Alınan", "STEP")):
            current.append(line)

if current:
    comments.append(" ".join(current))

print(f"Toplam {len(comments)-1} yorum analiz edilecek.")

# -----------------------------------
# GENEL SİNYALLER (DİNAMİK)
# -----------------------------------
def extract_signals(comment: str) -> dict:
    text = comment.lower()
    words = text.split()

    return {
        "short_comment": len(words) < 12,
        "generic_praise": any(w in text for w in [
            "harika", "mükemmel", "süper",
            "fiyat performans", "kesinlikle tavsiye"
        ]),
        "has_detail": any(w in text for w in [
            "kargo", "paket", "ilk", "gün",
            "kullandım", "performans"
        ]),
        "has_hesitation": any(w in text for w in [
            "ama", "fena değil", "emin değilim", "beklentim"
        ])
    }

# -----------------------------------
# PROMPT (⚠️ JSON ESCAPE EDİLDİ)
# -----------------------------------
PROMPT = """
You are analyzing Turkish e-commerce product reviews.

Your task:
Estimate the probability that the review was written by a bot.

Important:
- Turkish users often write short and simple reviews.
- Short or positive reviews are NOT automatically bots.
- Use signals only as context, not rules.

Respond ONLY in valid JSON:
{{
  "bot_probability": number between 0 and 1,
  "reason": "short explanation"
}}

Signals:
short_comment: {short_comment}
generic_praise: {generic_praise}
has_specific_detail: {has_detail}
contains_hesitation: {has_hesitation}

Review:
{review}
"""

# -----------------------------------
# ANALİZ
# -----------------------------------
results = []
start_time = time.time()

for idx, comment in enumerate(comments, 1):
    signals = extract_signals(comment)

    response = ollama.chat(
        model="llama3:8b",
        messages=[{
            "role": "user",
            "content": PROMPT.format(
                review=comment,
                short_comment=signals["short_comment"],
                generic_praise=signals["generic_praise"],
                has_detail=signals["has_detail"],
                has_hesitation=signals["has_hesitation"]
            )
        }],
        options={
            "temperature": 0,
            "num_predict": 90
        }
    )

    try:
        parsed = json.loads(response["message"]["content"])
        prob = float(parsed.get("bot_probability", 0.5))
        reason = parsed.get("reason", "")
    except Exception:
        prob = 0.5
        reason = "LLM output parse error"

    if prob >= 0.80:
        label = "bot"
    elif prob >= 0.40:
        label = "uncertain"
    else:
        label = "human"

    results.append({
        "comment_id": idx,
        "comment": comment,
        "signals": signals,
        "bot_probability": round(prob, 2),
        "label": label,
        "reason": reason
    })

end_time = time.time()

# -----------------------------------
# JSON KAYDET
# -----------------------------------
output = {
    "meta": {
        "total_comments": len(comments),
        "total_runtime_seconds": round(end_time - start_time, 2),
        "model": "llama3:8b",
        "decision_thresholds": {
            "bot": ">= 0.80",
            "uncertain": "0.40 – 0.79",
            "human": "< 0.40"
        }
    },
    "results": results
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("Analiz tamamlandı.")
print(f"Süre: {output['meta']['total_runtime_seconds']} saniye")
print(f"JSON çıktı: {OUTPUT_FILE}")
