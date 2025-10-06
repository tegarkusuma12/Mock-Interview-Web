from flask import Blueprint, render_template, request
from .evaluator import evaluate_answer

main = Blueprint("main", __name__)

@main.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        answer = request.form["answer"]
        scores, label, feedback = evaluate_answer(answer)
        result = {"scores": scores, "label": label, "feedback": feedback}
    return render_template("index.html", result=result)
