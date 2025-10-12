# app/evaluator.py
import random
import json
import re
from app.api_client import call_api
from app.guardrails import validate_answer

def extract_json_block(text: str):
    """Ambil blok JSON utuh dari teks, bukan hanya blok pertama"""
    try:
        # Cari posisi awal dan akhir kurung kurawal
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start:end+1]
    except Exception as e:
        print("ERROR extract_json_block:", repr(e))
    return None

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

        Penting: Balas HANYA dengan JSON valid, tanpa teks tambahan.
        Jika kamu menambahkan teks di luar JSON, jawabanmu dianggap tidak valid.

        Contoh format:
        {{
        "STAR": {{
            "Situation": "...",
            "Task": "...",
            "Action": "...",
            "Result": "..."
        }},
        "scores": {{
            "Relevance": 7,
            "Clarity": 6,
            "Structure": 5,
            "Confidence": 7,
            "Conciseness": 8
        }},
        "overall_feedback": "Ringkasan singkat"
        }}
        """

    try:
        feedback_raw = call_api(prompt)
        print("DEBUG raw:", feedback_raw)

        # Bersihkan format
        cleaned = feedback_raw.strip()
        cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"```$", "", cleaned, flags=re.MULTILINE).strip()

        # Ambil blok JSON
        json_block = extract_json_block(cleaned)
        if json_block:
            json_block = json_block.replace("\r", "").replace("\n", " ")
            json_block = re.sub(r"\s+", " ", json_block).strip()
            json_block = json_block.replace("“", "\"").replace("”", "\"").replace("’", "'")
            json_block = json_block.lstrip("\ufeff")

            print("DEBUG json_block:", json_block)

            # Validasi struktur minimal
            if '"scores"' in json_block and '"overall_feedback"' in json_block:
                try:
                    feedback = json.loads(json_block)
                except json.JSONDecodeError as e:
                    print("DEBUG JSON decode error:", e)
                    feedback = evaluate_answer(answer)
            else:
                print("DEBUG JSON tidak lengkap, fallback ke dummy")
                feedback = evaluate_answer(answer)
        else:
            print("DEBUG tidak menemukan blok JSON, fallback ke dummy")
            feedback = evaluate_answer(answer)

    except Exception as e:
        print("ERROR call_api:", repr(e))
        feedback = evaluate_answer(answer)
        feedback["overall_feedback"] = "[Dummy evaluator - API error] " + feedback.get("overall_feedback", "")

    # Sanitasi akhir
    feedback.setdefault("STAR", {
        "Situation": "[Fallback] Tidak tersedia.",
        "Task": "[Fallback] Tidak tersedia.",
        "Action": "[Fallback] Tidak tersedia.",
        "Result": "[Fallback] Tidak tersedia.",
    })
    feedback.setdefault("scores", {})
    feedback.setdefault("overall_feedback", "Tidak ada feedback.")

    print("DEBUG final feedback:", feedback)
    return {"Feedback": feedback}

def generate_narrative_feedback(role, level, answers, avg_scores, label):
    prompt = f"""
        Kamu adalah interviewer untuk role {role}, level {level}.
        Berikut adalah jawaban kandidat untuk {len(answers)} pertanyaan interview:
        {json.dumps(answers, indent=2)}

        Skor rata-rata tiap aspek:
        {json.dumps(avg_scores, indent=2)}
        Label keseluruhan: {label}

        Buat evaluasi naratif yang membahas kekuatan dan kelemahan kandidat.
        Gunakan bahasa profesional, ringkas, dan mudah dipahami reviewer.
        Jangan beri skor lagi. Fokus pada insight dan saran perbaikan.

        Contoh format:
        "Jawaban menunjukkan pemahaman yang baik tentang X, namun masih kurang dalam Y. Disarankan untuk..."

        Balas HANYA dengan teks naratif, tanpa JSON atau format lain.
        """

    try:
        feedback_raw = call_api(prompt)
        print("DEBUG narrative:", feedback_raw)
        return feedback_raw.strip()
    except Exception as e:
        print("ERROR narrative:", repr(e))
        return "⚠️ Gagal menghasilkan evaluasi naratif dari LLM."

def evaluate_session(role: str, level: str, answers: list):
    all_scores = []
    all_feedbacks = []
    all_stars = []  # <-- tambahkan ini
    sources = []

    for ans in answers:
        result = evaluate(role, level, ans)
        fb = result["Feedback"]
        all_scores.append(fb.get("scores", {}))
        all_feedbacks.append(fb.get("overall_feedback", ""))
        all_stars.append(fb.get("STAR", {}))  # <-- simpan STAR

        if "[Dummy evaluator" in fb.get("overall_feedback", ""):
            sources.append("Dummy")
        else:
            sources.append("LLM")

    aspects = ["Relevance", "Clarity", "Structure", "Confidence", "Conciseness"]
    avg_scores = {}
    for a in aspects:
        vals = [s.get(a, 0) for s in all_scores if a in s]
        avg_scores[a] = sum(vals) // len(vals) if vals else 0

    avg = sum(avg_scores.values()) / len(aspects)
    if avg >= 8.5:
        label = "A"
    elif avg >= 7:
        label = "B"
    else:
        label = "C"

    weakest = min(avg_scores, key=avg_scores.get)
    strongest = max(avg_scores, key=avg_scores.get)

    if all(src == "Dummy" for src in sources):
        source_flag = "Dummy"
        extra_note = "\n⚠️ Semua evaluasi menggunakan dummy (fallback)."
    else:
        source_flag = "LLM"
        extra_note = ""

    feedback = (
        f"Skor rata-rata wawancara: {label}. "
        f"Aspek terkuat: {strongest}. "
        f"Aspek yang perlu diperbaiki: {weakest}. "
        f"Jawabanmu dievaluasi dari {len(answers)} pertanyaan."
        f"{extra_note}"
    )
    narrative = generate_narrative_feedback(role, level, answers, avg_scores, label)

    return {
        "SessionFeedback": {
            "avg_scores": avg_scores,
            "label": label,
            "overall_feedback": feedback,
            "sources": sources,
            "source_flag": source_flag,
            "individual_feedbacks": all_feedbacks,
            "stars": all_stars,
            "narrative_feedback": narrative
        }
    }