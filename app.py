from flask import send_file
from reportlab.pdfgen import canvas

from flask import Flask, render_template, request
import sqlite3
import google.generativeai as genai
genai.configure(api_key="AQ.Ab8RN6Iv4uipTImFQ7MHIyhkdFraNug44fqlo3U_JdSu4eta5g")
                
        

model = genai.GenerativeModel("gemini-2.5-flash")

app = Flask(__name__)


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/download_report')
def download_report():

    pdf_file = "Interview_Report.pdf"

    c = canvas.Canvas(pdf_file)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(180, 800, "Interview Report")

    c.setFont("Helvetica", 12)

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM scores ORDER BY id DESC LIMIT 10"
    )

    data = cursor.fetchall()

    conn.close()

    y = 750

    for row in data:

        c.drawString(
            50,
            y,
            f"Subject: {row[1]}    Score: {row[2]}"
        )

        y -= 30

    c.save()

    return send_file(
        pdf_file,
        as_attachment=True
    )


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(username,password) VALUES (?,?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return "User Registered Successfully!"

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return render_template('dashboard.html')

        return "Invalid Username or Password"

    return render_template('login.html')


@app.route('/python')
def python_questions():

    questions = [
        "What is Python?",
        "What is a List?",
        "Difference between List and Tuple?",
        "What is OOP?",
        "What is a Dictionary?"
    ]

    return render_template(
        'questions.html',
        topic="Python",
        questions=questions
    )


@app.route('/dbms')
def dbms_questions():

    questions = [
        "What is DBMS?",
        "What is Primary Key?",
        "What is Normalization?",
        "Difference between SQL and NoSQL?",
        "What is Foreign Key?"
    ]

    return render_template(
        'questions.html',
        topic="DBMS",
        questions=questions
    )


@app.route('/os')
def os_questions():

    questions = [
        "What is Operating System?",
        "What is Process?",
        "What is Thread?",
        "What is Deadlock?",
        "What is Scheduling?"
    ]

    return render_template(
        'questions.html',
        topic="Operating System",
        questions=questions
    )


@app.route('/cn')
def cn_questions():

    questions = [
        "What is Computer Network?",
        "What is IP Address?",
        "What is Router?",
        "What is DNS?",
        "What is TCP/IP?"
    ]

    return render_template(
        'questions.html',
        topic="Computer Networks",
        questions=questions
    )

@app.route('/generate/<subject>')
def generate_questions(subject):

    prompt = f"""
Generate 5 technical interview questions for {subject}.

Only give questions.
Number them.
"""

    response = model.generate_content(prompt)

    questions = response.text.split("\n")

    questions = [
        q.replace("1.","")
         .replace("2.","")
         .replace("3.","")
         .replace("4.","")
         .replace("5.","")
         .strip()
        for q in questions
        if q.strip()
    ]

    questions = questions[:5]

    return render_template(
        "questions.html",
        topic=subject,
        questions=questions
    )

@app.route('/submit_answers', methods=['POST'])
def submit_answers():

    topic = request.form.get("topic")

    answer1 = request.form.get("answer1")
    answer2 = request.form.get("answer2")
    answer3 = request.form.get("answer3")
    answer4 = request.form.get("answer4")
    answer5 = request.form.get("answer5")

    prompt = f"""
You are a professional technical interviewer.

Subject: {topic}

Candidate Answers:

1. {answer1}
2. {answer2}
3. {answer3}
4. {answer4}
5. {answer5}

Give output EXACTLY in this format:

Score: X/10

Strengths:
- point 1
- point 2

Weak Areas:
- point 1
- point 2

Suggestions:
- point 1
- point 2

Final Feedback:
Short professional feedback.
"""

    response = model.generate_content(prompt)

    feedback = response.text

    score = "Not Available"

    for line in feedback.split("\n"):
        if "Score:" in line:
            score = line.strip()
            break

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO scores(subject,score) VALUES (?,?)",
        (topic, score)
    )

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        feedback=feedback
    )

@app.route('/history')
def history():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM scores ORDER BY id DESC"
    )

    data = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        data=data
    )


if __name__ == '__main__':
    app.run(debug=True)