# gradio_app.py
import gradio as gr
from app.chat_interview import InterviewSession
from app.evaluator import evaluate_session

# state global
session = None

def start_interview(role, level, num_questions):
    global session
    session = InterviewSession(role, level, num_questions)
    q, source = session.next_question()
    msg = f"Pertanyaan 1 ({role}-{level}): {q}"
    if source == "Fallback":
        msg += "\n⚠️ (Pertanyaan ini berasal dari fallback, bukan hasil LLM)"
    # mulai dengan riwayat kosong, lalu tambahkan pertanyaan pertama
    return [(None, msg)]

def chat_flow(user_answer, history):
    global session
    session.record_answer(user_answer)

    if not session.is_finished():
        q, source = session.next_question()
        msg = f"Pertanyaan {session.current_index} ({session.role}-{session.level}): {q}"
        if source == "Fallback":
            msg += "\n⚠️ (Pertanyaan ini berasal dari fallback, bukan hasil LLM)"
        history.append((user_answer, msg))
        # return 7 output: chatbot, table, feedback, situation, task, action, result
        return history, None, None, "", "", "", ""
    else:
        result = evaluate_session(session.role, session.level, session.get_all_answers())
        fb = result["SessionFeedback"]

        # Ambil STAR dari jawaban terakhir
        stars = fb.get("stars", [])
        last_star = stars[-1] if stars else {}
        situation = last_star.get("Situation", "")
        task = last_star.get("Task", "")
        action = last_star.get("Action", "")
        result_text = last_star.get("Result", "")

        # Skor rata-rata sesi
        table_data = [[k, v] for k, v in fb["avg_scores"].items()]
        feedback_text = fb["overall_feedback"]

        history.append((user_answer, f"=== HASIL WAWANCARA ===\nLabel: {fb['label']}"))

        return history, table_data, feedback_text, situation, task, action, result_text

with gr.Blocks() as demo:
    gr.Markdown("# Mock Interview (Prototype)")

    role = gr.Dropdown(
        choices=["Data Scientist", "Data Analyst", "Data Engineer", "AI Engineer"],
        label="Pilih Role"
    )
    level = gr.Dropdown(
        choices=["Beginner", "Intermediate", "Advanced"],
        label="Pilih Level"
    )
    num_q = gr.Slider(1, 5, value=3, step=1, label="Jumlah Pertanyaan")

    start_btn = gr.Button("Mulai Wawancara")
    chatbot = gr.Chatbot(label="Interview Chat")
    answer_box = gr.Textbox(label="Jawabanmu", placeholder="Tulis jawaban di sini...")
    submit_btn = gr.Button("Submit Jawaban")

    # Tambahan untuk evaluasi structured
    with gr.Row():
        with gr.Column():
            gr.Markdown("### STAR Analysis")
            star_situation = gr.Textbox(label="Situation")
            star_task = gr.Textbox(label="Task")
            star_action = gr.Textbox(label="Action")
            star_result = gr.Textbox(label="Result")
        with gr.Column():
            gr.Markdown("### Scores & Feedback")
            eval_table = gr.Dataframe(headers=["Aspek", "Skor"], label="Detail Skor")
            eval_feedback = gr.Textbox(label="Feedback Ringkas")

    # alur
    start_btn.click(start_interview, [role, level, num_q], chatbot)
    answer_box.submit(
        chat_flow,
        [answer_box, chatbot],
        [chatbot, eval_table, eval_feedback, star_situation, star_task, star_action, star_result]
    )
    submit_btn.click(
        chat_flow,
        [answer_box, chatbot],
        [chatbot, eval_table, eval_feedback, star_situation, star_task, star_action, star_result]
    )


if __name__ == "__main__":
    demo.launch(share=True)
