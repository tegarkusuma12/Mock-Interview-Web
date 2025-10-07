import random
import json
import re
from app.api_client import call_api
from app.guardrails import validate_answer

def evaluate_answer(answer: str):
    """Fallback dummy evaluator dengan skor random + placeholder STAR"""
    aspects = ["Relevance", "Clarity", "Structure", "Confidence", "Conciseness"]
    scores = {a: random.randint(60, 95) for a in aspects}
    avg = sum(scores.values()) / len(scores)
    if avg >= 85:
        label = "A"
    elif avg >= 70:
        label = "B"
    else:
        label = "C"
    feedback = f"Jawabanmu dinilai {label}. Perhatikan aspek dengan skor terendah untuk perbaikan."
    return {
        "STAR": {
            "Situation": "[Dummy evaluator] Tidak ada situasi yang dijelaskan.",
            "Task": "[Dummy evaluator] Tidak ada tugas yang dijelaskan.",
            "Action": "[Dummy evaluator] Tidak ada tindakan yang dijelaskan.",
            "Result": "[Dummy evaluator] Tidak ada hasil yang dijelaskan."
        },
        "scores": scores,
        "overall_feedback": "[Dummy evaluator] " + feedback
    }

def extract_json_block(text: str):
    """Ambil blok JSON pertama dari teks dengan regex"""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)
    return None

def evaluate(role, level, answer):
    valid, msg = validate_answer(answer)
    if not valid:
        return {"Feedback": {
            "STAR": {
                "Situation": "[Guardrail] Jawaban tidak valid.",
                "Task": "[Guardrail] Jawaban tidak valid.",
                "Action": "[Guardrail] Jawaban tidak valid.",
                "Result": "[Guardrail] Jawaban tidak valid."
            },
            "scores": {},
            "overall_feedback": msg
        }}

    prompt = f"""
    Kamu adalah interviewer untuk role {role}, level {level}.
    Evaluasi jawaban berikut: "{answer}"

    Gunakan framework STAR (Situation, Task, Action, Result).
    Berikan skor 1–10 untuk aspek:
    - Relevance
    - Clarity
    - Structure
    - Confidence
    - Conciseness

    Balas HANYA dalam format JSON valid, tanpa teks tambahan.
    {{
      "STAR": {{
        "Situation": "...",
        "Task": "...",
        "Action": "...",
        "Result": "..."
      }},
      "scores": {{
        "Relevance": <1-10>,
        "Clarity": <1-10>,
        "Structure": <1-10>,
        "Confidence": <1-10>,
        "Conciseness": <1-10>
      }},
      "overall_feedback": "<ringkasan singkat>"
    }}
    """

    try:
        feedback_raw = call_api(prompt)
        print("DEBUG raw:", feedback_raw)

        # coba ekstrak blok JSON dengan regex
        json_block = extract_json_block(feedback_raw)
        if json_block:
            feedback = json.loads(json_block)
        else:
            print("DEBUG tidak menemukan blok JSON, fallback ke dummy")
            feedback = evaluate_answer(answer)

    except Exception as e:
        print("ERROR call_api:", repr(e))
        feedback = evaluate_answer(answer)
        feedback["overall_feedback"] = "[Dummy evaluator - API error] " + feedback.get("overall_feedback", "")

    # Sanitasi minimal
    feedback.setdefault("STAR", {
        "Situation": "[Fallback] Tidak tersedia.",
        "Task": "[Fallback] Tidak tersedia.",
        "Action": "[Fallback] Tidak tersedia.",
        "Result": "[Fallback] Tidak tersedia.",
    })
    feedback.setdefault("scores", {})
    feedback.setdefault("overall_feedback", "Tidak ada feedback.")

    return {"Feedback": feedback}