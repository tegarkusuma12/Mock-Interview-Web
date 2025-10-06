import re

def validate_answer(answer: str):
    # contoh aturan sederhana
    if not answer.strip():
        return False, "Jawaban kosong, silakan isi dulu."
    if len(answer.split()) < 3:
        return False, "Jawaban terlalu pendek, coba lebih detail."
    if re.search(r"(badword1|badword2)", answer.lower()):
        return False, "Jawaban mengandung kata terlarang."
    return True, None