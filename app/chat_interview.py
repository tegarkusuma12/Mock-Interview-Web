# app/chat_interview.py
from app.question_bank import get_question, QUESTIONS
import random

class InterviewSession:
    def __init__(self, role, level, num_questions):
        self.role = role
        self.level = level
        self.num_questions = num_questions
        self.current_index = 0
        self.questions = []
        self.answers = []

    def record_answer(self, answer):
        self.answers.append(answer)

    def is_finished(self):
        return self.current_index >= self.num_questions

    def next_question(self):
        if self.is_finished():
            return None, None

        q, source = get_question(self.role, self.level)

        tried = 0
        while q in self.questions and tried < 3:
            q, source = get_question(self.role, self.level)
            tried += 1

        if q in self.questions:
            # fallback ke bank jika masih duplikat
            try:
                q = random.choice(QUESTIONS[self.role][self.level])
                source = "Fallback"
            except Exception:
                pass

        self.questions.append(q)
        self.current_index += 1
        return q, source

    def get_all_answers(self):
        return self.answers


# Debug print untuk memastikan class ini sudah benar ter-load
if __name__ == "__main__":
    print("DEBUG: InterviewSession loaded dengan method:", dir(InterviewSession))
