from flask import Flask, render_template, request, redirect
import sqlite3
import re
from datetime import datetime
import google.generativeai as genai
app = Flask(__name__)

genai.configure(api_key="YOUR_API_KEY")

model = genai.GenerativeModel("gemini-1.5-flash")
# ==========================
# Database Create
# ==========================
def init_db():
    conn = sqlite3.connect('patients.db')

    conn.execute('''
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        dob TEXT,
        email TEXT,
        glucose REAL,
        haemoglobin REAL,
        cholesterol REAL,
        remarks TEXT
    )
    ''')

    conn.commit()
    conn.close()


# ==========================
# Health Prediction Function
# ==========================
def predict_health(glucose, haemoglobin, cholesterol):

    prompt = f"""
    Patient Blood Report

    Glucose: {glucose}
    Haemoglobin: {haemoglobin}
    Cholesterol: {cholesterol}

    Predict possible disease risk.
    Give only one short remark.
    """

    try:
        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        print("Gemini Error:", e)
        return "AI Prediction Failed"

# ==========================
# Home Page (Read)
# ==========================
@app.route('/')
def home():

    conn = sqlite3.connect('patients.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM patients")

    patients = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        patients=patients
    )


# ==========================
# Add Patient (Create)
# ==========================
@app.route('/add', methods=['GET', 'POST'])
def add_patient():

    if request.method == 'POST':

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']
        glucose = request.form['glucose']
        haemoglobin = request.form['haemoglobin']
        cholesterol = request.form['cholesterol']

        # Email Validation
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

        if not re.match(email_pattern, email):
            return "Invalid Email Address"

        # DOB Validation
        dob_date = datetime.strptime(dob, "%Y-%m-%d")

        if dob_date > datetime.now():
            return "DOB cannot be future date"

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        conn = sqlite3.connect('patients.db')

        conn.execute(
            '''
            INSERT INTO patients
            (fullname,dob,email,glucose,haemoglobin,cholesterol,remarks)
            VALUES (?,?,?,?,?,?,?)
            ''',
            (
                fullname,
                dob,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            )
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template("add_patient.html")


# ==========================
# Edit Patient (Update)
# ==========================
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):

    conn = sqlite3.connect('patients.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']
        glucose = request.form['glucose']
        haemoglobin = request.form['haemoglobin']
        cholesterol = request.form['cholesterol']

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        cursor.execute(
            '''
            UPDATE patients
            SET fullname=?,
                dob=?,
                email=?,
                glucose=?,
                haemoglobin=?,
                cholesterol=?,
                remarks=?
            WHERE id=?
            ''',
            (
                fullname,
                dob,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks,
                id
            )
        )

        conn.commit()
        conn.close()

        return redirect('/')

    cursor.execute(
        "SELECT * FROM patients WHERE id=?",
        (id,)
    )

    patient = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_patient.html",
        patient=patient
    )


# ==========================
# Delete Patient
# ==========================
@app.route('/delete/<int:id>')
def delete_patient(id):

    conn = sqlite3.connect('patients.db')

    conn.execute(
        "DELETE FROM patients WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# ==========================
# Run App
# ==========================
if __name__ == '__main__':
    init_db()
    app.run(debug=True)