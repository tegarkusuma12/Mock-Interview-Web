import gradio as gr
from app.question_bank import get_question
from app.evaluator import evaluate

def run_evaluate(role, level, answer):
    try:
        eval_result = evaluate(role, level, answer)
        print("DEBUG eval_result:", eval_result)
    except Exception as e:
        print("ERROR evaluate():", repr(e))
        return ("[Error]", "[Error]", "[Error]", "[Error]", {}, "Terjadi kesalahan saat evaluasi.")

    fb = eval_result.get("Feedback", {}) if isinstance(eval_result, dict) else {}
    star = fb.get("STAR", {}) if isinstance(fb, dict) else {}
    scores = fb.get("scores", {}) if isinstance(fb, dict) else {}
    overall = fb.get("overall_feedback", "Tidak ada feedback.")

    return (
        str(star.get("Situation", "")),
        str(star.get("Task", "")),
        str(star.get("Action", "")),
        str(star.get("Result", "")),
        scores if isinstance(scores, dict) else {},
        str(overall)
    )

with gr.Blocks() as demo:
    gr.Markdown("## Mock Interview Evaluator (Prototype)")

    role = gr.Dropdown(choices=["Data Analyst", "Machine Learning Engineer"], label="Pilih Role")
    level = gr.Dropdown(choices=["Beginner", "Intermediate"], label="Pilih Level")
    question = gr.Textbox(label="Pertanyaan", interactive=False)
    answer = gr.Textbox(label="Jawaban", lines=5, placeholder="Tulis jawabanmu di sini...")

    btn_q = gr.Button("Dapatkan Pertanyaan")
    btn_eval = gr.Button("Submit Jawaban")

    with gr.Row():
        with gr.Column():
            gr.Markdown("### STAR Analysis")
            situation = gr.Textbox(label="Situation")
            task = gr.Textbox(label="Task")
            action = gr.Textbox(label="Action")
            result = gr.Textbox(label="Result")
        with gr.Column():
            gr.Markdown("### Scores & Feedback")
            scores = gr.JSON(label="Scores")
            feedback = gr.Textbox(label="Overall Feedback")

    btn_q.click(get_question, [role, level], question)
    btn_eval.click(run_evaluate, [role, level, answer],
                   [situation, task, action, result, scores, feedback])

if __name__ == "__main__":
    demo.launch(share=True)