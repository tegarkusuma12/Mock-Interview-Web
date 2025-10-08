# app/question_bank.py
import random
from app.api_client import call_api

QUESTIONS = {
    "Data Scientist": {
        "Beginner": [
            "Apa perbedaan supervised dan unsupervised learning?",
            "Jelaskan apa itu overfitting dalam machine learning."
        ],
        "Intermediate": [
            "Bagaimana cara memilih metrik evaluasi untuk dataset yang imbalanced?",
            "Kapan kamu akan menggunakan PCA dalam proyek data?"
        ],
        "Advanced": [
            "Ceritakan pengalaman mendesain pipeline ML end-to-end.",
            "Bagaimana kamu melakukan feature engineering untuk data teks yang kompleks?"
        ]
    },
    "Data Analyst": {
        "Beginner": [
            "Apa itu data cleaning dan mengapa penting?",
            "Sebutkan perbedaan antara data kuantitatif dan kualitatif."
        ],
        "Intermediate": [
            "Bagaimana cara menangani missing values dalam dataset besar?",
            "Jelaskan perbedaan antara join dan union di SQL."
        ],
        "Advanced": [
            "Bagaimana kamu membangun dashboard interaktif untuk stakeholder?",
            "Ceritakan pengalamanmu membuat analisis ad-hoc yang berdampak besar."
        ]
    },
    "Data Engineer": {
        "Beginner": [
            "Apa itu ETL dalam konteks data pipeline?",
            "Jelaskan perbedaan database relasional dan non-relasional."
        ],
        "Intermediate": [
            "Bagaimana kamu mengoptimasi query SQL yang lambat?",
            "Apa strategi untuk menangani data streaming dalam skala besar?"
        ],
        "Advanced": [
            "Bagaimana kamu mendesain arsitektur data lake untuk perusahaan besar?",
            "Ceritakan pengalamanmu mengelola pipeline data dengan volume miliaran record."
        ]
    },
    "AI Engineer": {
        "Beginner": [
            "Apa perbedaan AI, ML, dan Deep Learning?",
            "Jelaskan apa itu neural network secara sederhana."
        ],
        "Intermediate": [
            "Bagaimana kamu memilih arsitektur deep learning untuk kasus tertentu?",
            "Apa tantangan utama dalam deployment model AI ke production?"
        ],
        "Advanced": [
            "Ceritakan pengalamanmu mengoptimasi inference model agar lebih cepat.",
            "Bagaimana kamu memastikan fairness dan mengurangi bias dalam model AI?"
        ]
    }
}

def get_question(role: str, level: str):
    prompt = f"""
    Kamu adalah pewawancara untuk role {role}, level {level}.
    Tugasmu: berikan SATU pertanyaan wawancara yang relevan untuk level tersebut.

    Instruksi:
    - Bahasa: Indonesia.
    - Nada: profesional, langsung sebagai pewawancara.
    - Output HANYA SATU kalimat pertanyaan.
    - Jangan menambahkan kata pengantar seperti "Baik", "Berikut pertanyaannya", atau penjelasan lain.
    - Jangan membuat lebih dari SATU pertanyaan.
    - Format BALASAN: tulis SATU kalimat tanya, contoh:
    "Apa perbedaan supervised dan unsupervised learning?"
        """.strip()

    try:
        raw = call_api(prompt)
        print("DEBUG get_question raw:", raw)
        if raw and not str(raw).startswith("Error"):
            # Ambil hanya kalimat pertama yang berakhir dengan tanda tanya
            for line in raw.splitlines():
                line = line.strip()
                if line.endswith("?"):
                    return line, "LLM"
            # fallback kalau tidak ada tanda tanya
            return raw.strip().split(".")[0], "LLM"
    except Exception as e:
        print("ERROR get_question API:", repr(e))

    # fallback
    try:
        return random.choice(QUESTIONS[role][level]), "Fallback"
    except KeyError:
        return "Role/Level tidak tersedia.", "Fallback"