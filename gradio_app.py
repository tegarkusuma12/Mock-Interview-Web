import gradio as gr
from app.guardrails import validate_answer
from app.api_client import call_api
from app.question_bank import get_question

def evaluate(role, level, answer):
    valid, msg = validate_answer(answer)
    if not valid:
        return {"Error": msg}
    
    # Prompt untuk LLM
    prompt = f"""
    Kamu adalah interviewer untuk role {role}, level {level}.
    Evaluasi jawaban berikut secara singkat dan beri feedback yang jelas:
    "{answer}"
    """
    
    feedback = call_api(prompt)
    
    return {
        "Role": role,
        "Level": level,
        "Feedback": feedback
    }

with gr.Blocks() as demo:
    gr.Markdown("## Mock Interview Evaluator (Prototype)")

    role = gr.Dropdown(choices=["Data Analyst", "Machine Learning Engineer"], label="Pilih Role")
    level = gr.Dropdown(choices=["Beginner", "Intermediate"], label="Pilih Level")
    question = gr.Textbox(label="Pertanyaan", interactive=False)
    answer = gr.Textbox(label="Jawaban", lines=5, placeholder="Tulis jawabanmu di sini...")
    output = gr.JSON(label="Hasil Evaluasi")

    btn_q = gr.Button("Dapatkan Pertanyaan")
    btn_eval = gr.Button("Submit Jawaban")

    btn_q.click(get_question, inputs=[role, level], outputs=question)
    btn_eval.click(evaluate, inputs=[role, level, answer], outputs=output)

if __name__ == "__main__":
    demo.launch(share=True)