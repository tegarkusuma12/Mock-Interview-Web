import random

QUESTIONS = {
    "Data Analyst": {
        "Beginner": [
            "Apa itu data cleaning dan mengapa penting?",
            "Sebutkan perbedaan antara data kuantitatif dan kualitatif."
        ],
        "Intermediate": [
            "Bagaimana cara menangani missing values dalam dataset besar?",
            "Jelaskan perbedaan antara join dan union di SQL."
        ]
    },
    "Machine Learning Engineer": {
        "Beginner": [
            "Apa itu supervised learning?",
            "Jelaskan perbedaan antara classification dan regression."
        ]
    }
}

def get_question(role: str, level: str) -> str:
    """Ambil pertanyaan sesuai role & level"""
    if role not in QUESTIONS or level not in QUESTIONS[role]:
        return "Role/Level tidak tersedia."
    return random.choice(QUESTIONS[role][level])
