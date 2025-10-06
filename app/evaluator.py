import random

def evaluate_answer(answer: str):
    aspects = ["Relevance", "Clarity", "Structure", "Confidence", "Conciseness"]

    # contoh dummy scoring
    scores = {a: random.randint(60, 95) for a in aspects}

    avg = sum(scores.values()) / len(scores)
    if avg >= 85:
        label = "A"
    elif avg >= 70:
        label = "B"
    else:
        label = "C"

    feedback = f"Jawabanmu dinilai {label}. Perhatikan aspek dengan skor terendah untuk perbaikan."
    return scores, label, feedback
