from flask import Flask, render_template, request, send_file, session, redirect, url_for
from database import get_connection
from werkzeug.utils import secure_filename
from resume_parser import extract_text
from gemini_ai import generate_questions, evaluate_answer, evaluate_full_interview

import os
import random

app = Flask(__name__)

app.secret_key = "AQ.Ab8RN6LicbBXUioZ4cT1MqbcFQ6e3gW5izS5MCppeyQWy2qXvg"

latest_report = {}

# ---------------- HOME ----------------

@app.route('/')
def home():

    username = session.get("username")

    return render_template(
        "index.html",
        username=username
    )


# ---------------- REGISTER ----------------

@app.route('/register')
def register():
    return render_template("register.html")


@app.route('/save_user', methods=['POST'])
def save_user():

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO users(name,email,password)
    VALUES(%s,%s,%s)
    """

    cursor.execute(query, (name, email, password))

    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for("login"))


# ---------------- LOGIN ----------------

@app.route('/login')
def login():
    return render_template("login.html")


@app.route('/check_login', methods=['POST'])
def check_login():

    email = request.form["email"]
    password = request.form["password"]

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT * FROM users
    WHERE email=%s AND password=%s
    """

    cursor.execute(query, (email, password))

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:

        session["username"] = user[1]

        return redirect(url_for("home"))

    else:

        return "Invalid Email or Password"


# ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for("home"))


# ---------------- RESUME PAGE ----------------

@app.route('/resume')
def resume():

    return render_template("upload_resume.html")


# ---------------- RESUME ANALYSIS ----------------

@app.route('/upload_resume', methods=['POST'])
def upload_resume():

    global latest_report

    file = request.files["resume"]

    if file.filename == "":
        return "No file selected"

    filename = secure_filename(file.filename)

    upload_folder = "uploads"

    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)

    filepath = os.path.join(upload_folder, filename)

    file.save(filepath)

    # Extract text from PDF

    resume_text = extract_text(filepath)

    # Gemini Analysis

    ai_data = generate_questions(resume_text)
    print(ai_data)
    latest_report = ai_data

    return render_template(

        "dashboard.html",

        username=session.get("username"),

        result=ai_data,

        resume_score=ai_data["resume_score"],

        ats_score=ai_data["ats_score"],

        skills_found=ai_data["skills_found"],

        readiness=ai_data["readiness"],

        summary=ai_data["summary"],

        strengths=ai_data["strengths"],

        improvements=ai_data["improvements"],

        companies=ai_data["companies"],

        learning=ai_data["learning"],

        roadmap=ai_data["roadmap"],
        career_prediction=ai_data["career_prediction"],
        ats_present=ai_data["ats_keywords_present"],
        ats_missing=ai_data["ats_keywords_missing"]
        )

# ---------------- MOCK INTERVIEW ----------------
@app.route('/mock_interview')
def mock_interview():

    questions = [

        "Tell me about yourself.",

        "What are your strengths?",

        "What are your weaknesses?",

        "Why should we hire you?",

        "Why do you want to join our company?",

        "Describe a challenging project you worked on.",

        "Tell me about a time you worked in a team.",

        "How do you handle pressure?",

        "Where do you see yourself in 5 years?",

        "Explain your final year project.",

        "What is your biggest achievement?",

        "Why did you choose Computer Science?",

        "What programming languages do you know?",

        "What are your hobbies?",

        "How do you manage deadlines?"

    ]

    random.shuffle(questions)

    session["questions"] = questions[:5]

    session["current_question"] = 0

    session["answers"] = []

    return redirect(url_for("show_question"))
@app.route("/question")
def show_question():

    index = session.get("current_question", 0)

    questions = session.get("questions", [])

    if index >= len(questions):
        return redirect(url_for("finish_interview"))

    return render_template(

        "mock_interview.html",

        question=questions[index],

        question_no=index + 1,

        total_questions=len(questions),

        username=session.get("username")

    )
@app.route("/next_question", methods=["POST"])
def next_question():

    answer = request.form["answer"]

    answers = session.get("answers", [])

    answers.append(answer)

    session["answers"] = answers

    session["current_question"] += 1

    if session["current_question"] >= len(session["questions"]):
        return redirect(url_for("finish_interview"))

    return redirect(url_for("show_question"))
@app.route("/finish_interview")
def finish_interview():

    questions = session.get("questions", [])
    answers = session.get("answers", [])

    report = evaluate_full_interview(questions, answers)

    # ---------- Extract Overall Score ----------
    import re

    score = 0

    match = re.search(r'(\d+)\s*/\s*100', report)

    if match:
        score = int(match.group(1))

    # ---------- Combine Questions & Answers ----------

    interview_summary = ""

    for i in range(len(questions)):
        interview_summary += f"Q{i+1}: {questions[i]}\n"
        interview_summary += f"A{i+1}: {answers[i]}\n\n"

    # ---------- Save to Database ----------

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO interview_history
    (username, question, score, feedback)
    VALUES (%s,%s,%s,%s)
    """

    cursor.execute(
        query,
        (
            session.get("username"),
            interview_summary,
            score,
            report
        )
    )

    conn.commit()

    cursor.close()
    conn.close()

    return render_template(
        "interview_result.html",
        result=report,
        username=session.get("username")
    )

# ---------------- EVALUATE ANSWER ----------------

@app.route('/evaluate', methods=['POST'])
def evaluate():

    question = request.form["question"]
    answer = request.form["answer"]

    ai_result = evaluate_answer(question, answer)

    return render_template(
        "interview_result.html",
        result=ai_result,
        username=session.get("username")
    )


# ---------------- DOWNLOAD PDF ----------------
@app.route("/history")
def history():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT *
    FROM interview_history
    WHERE username=%s
    ORDER BY interview_date DESC
    """

    cursor.execute(
        query,
        (session.get("username"),)
    )

    interviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "interview_history.html",
        interviews=interviews,
        username=session.get("username")
    )

@app.route('/download_pdf')
def download_pdf():

    global latest_report

    if not latest_report:
        return "No report available."

    filename = create_pdf(latest_report)

    return send_file(
        filename,
        as_attachment=True,
        download_name="AI_Career_Report.pdf",
        mimetype="application/pdf"
    )
# ---------------- ERROR HANDLERS ----------------

@app.errorhandler(404)
def not_found(error):

    return render_template(

        "404.html"

    ), 404


@app.errorhandler(500)
def server_error(error):

    return render_template(

        "500.html"

    ), 500


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    app.run(

        debug=True

    )