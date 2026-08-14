from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file,jsonify
from fpdf import FPDF
import sqlite3
import pickle
import os
import logging  
import numpy as np
import pandas as pd
import json
import random
from datetime import datetime


app = Flask(__name__, static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'your_secret_key')

# Set up logging
logging.basicConfig(level=logging.DEBUG)

# Load the model
try:
    pipe = pickle.load(open("Naive_model.pkl", "rb"))
except FileNotFoundError:
    logging.error("Model file not found. Please ensure 'Naive_model.pkl' is in the correct location.")
    exit(1)  # Stop the application if the model is missing

# def init_db():
#     conn = sqlite3.connect('database.db')
#     c = conn.cursor()

#     # Create users table if not exists
#     c.execute('''CREATE TABLE IF NOT EXISTS users
#                 (id INTEGER PRIMARY KEY, 
#                 username TEXT, 
#                 password TEXT,
#                 email TEXT)''')  # ✅ Added email column here

#     # Create classifications table if not exists
#     c.execute('''CREATE TABLE IF NOT EXISTS classifications
#                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
#                 username TEXT, 
#                 email TEXT, 
#                 message TEXT, 
#                 result TEXT)''')

#     conn.commit()
#     conn.close()

@app.route('/')
def home():
    logging.debug("Rendering home page")
    return render_template('index.html')

@app.route('/home')  # Redirect /home to /
def home_redirect():
    return redirect(url_for('home'))  # Redirects /home → /

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    name = request.form['name']
    email = request.form['email']
    subject = request.form['subject']
    message = request.form['message']

    # (Optional) Print to console for debugging
    print(f"Received message from {name} ({email}): {message}")

    # Flash a success message (if you have flash messaging enabled)
    flash('Your message has been sent successfully!', 'success')

    return redirect(url_for('contact'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['username'] = username
            return redirect(url_for('classify'))
        else:
            flash('Invalid credentials')
    logging.debug("Rendering login page")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
# The `SELECT email, message, result` statement is used in a SQL query to select specific
# columns (`email`, `message`, `result`) from a table in a database. In this case, it is being
# used to retrieve the email, message, and result fields from the `classifications` table in
# the database for a specific user.
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        # Insert data into users table
        c.execute('INSERT INTO users (name, email, username, password) VALUES (?, ?, ?, ?)', 
                (name, email, username, password))
        conn.commit()
        conn.close()

        flash('Registration successful!')
        return redirect(url_for('login'))

    logging.debug("Rendering register page")
    return render_template('register.html')

#Quiz- Load questions from a JSON file
def load_questions():
    file_path = os.path.join(os.getcwd(), 'data', 'questions.json')  # Ensures correct path
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

    
@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

@app.route('/get-questions')
def get_questions():
    file_path = os.path.join(os.getcwd(), 'data', 'questions.json')
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            questions = json.load(file)
        return jsonify(questions)  # Return JSON response
    except Exception as e:
        return jsonify({"error": str(e)}), 500  # Return error if file not found


@app.route('/classify', methods=["GET", "POST"])
def classify():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method == "POST":
        email_text = request.form.get("email")
        file = request.files.get("email_file")

        if email_text:  # ✅ Case 1: Single email input
            try:
                print("Received Email:", email_text)  # Debugging statement
                pred = pipe.predict([email_text])
                print("Raw Model Prediction:", pred)  # Debugging statement

                prediction = "Spam" if pred[0] == 1 else "Not Spam"
                print("Final Prediction:", prediction)  # Debugging statement

                # Save classification result to database
                conn = sqlite3.connect('database.db')
                c = conn.cursor()
                c.execute('''
                    INSERT INTO classifications (username, email, message, result) 
                    VALUES (?, ?, ?, ?)''', 
                    (session['username'], email_text, email_text, prediction))
                conn.commit()
                conn.close()

                print("Rendering show.html with Prediction:", prediction)  # Debugging statement
                return render_template("show.html", prediction=prediction, email=email_text)

            except Exception as e:
                print("Error in prediction:", e)  # Debugging statement
                flash(f"Error in prediction: {e}", "danger")
                return redirect(url_for("classify"))


        elif file:  # ✅ Case 2 & 3: File Upload
            try:
                if file.filename.endswith(".csv"):  # CSV File Processing
                    df = pd.read_csv(file)  
                    emails = df['email'].tolist()  

                elif file.filename.endswith(".txt"):  # TXT File Processing
                    content = file.read().decode("utf-8")  
                    emails = content.strip().split("\n")  
                    emails = [email.strip().replace("\n", " ") for email in emails]  

                else:
                    flash("Invalid file format. Please upload a .csv or .txt file.", "warning")
                    return redirect(url_for("classify"))

                # ✅ Classify Emails (Move this inside `try`)
                predictions = pipe.predict(emails)
                results = ["Spam" if p == 1 else "Not Spam" for p in predictions]

                # ✅ Store results in DataFrame
                df = pd.DataFrame({"email": emails, "prediction": results})
                output_file = "classified_emails.csv"
                df.to_csv(output_file, index=False)  

                return send_file(output_file, as_attachment=True)  

            except Exception as e:
                flash(f"Error processing file: {e}", "danger")
                return redirect(url_for("classify"))

        else:  # ✅ Correct Placement of `else`
            flash("Please enter text or upload a valid file!", "warning")
            return redirect(url_for("classify"))

    return render_template("index.html")  # ✅ Default render on GET request

def fetch_latest_classification(username):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        SELECT email, message, result 
        FROM classifications 
        WHERE username = ? 
        ORDER BY id DESC 
        LIMIT 1
    ''', (username,))
    latest_classification = c.fetchone()
    conn.close()
    return latest_classification


@app.route('/logout')
def logout():
    session.pop('username', None)
    logging.debug("User logged out, redirecting to home page")
    return redirect(url_for('home'))

@app.route('/download_report')
def download_report():
    if 'username' not in session:
        logging.debug("User not logged in, redirecting to login page")
        return redirect(url_for('login'))

    username = session['username']
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Get user details
    c.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = c.fetchone()

    # Get latest classified email
    c.execute('SELECT email, message, result FROM classifications WHERE username = ? ORDER BY id DESC LIMIT 1', (username,))
    latest_classification = c.fetchone()

    conn.close()

    if user and latest_classification:
        # Generate report
        report_filename = generate_report(user, latest_classification)
        return send_file(report_filename, as_attachment=True)

    flash("No classification history found.")
    return redirect(url_for('classify'))  # Redirect if no classification history

def generate_report(user_data, latest_classification):
    print("Debugging user_data:", user_data)  # Check if email exists in user_data
    print("Function generate_report called")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Add border
    pdf.rect(5.0, 5.0, 200.0, 287.0)  # (x, y, width, height)

    # Header
    pdf.cell(200, 10, txt="User Report", ln=True, align="C")
    pdf.ln(10)

    # User Information
    pdf.cell(200, 10, txt=f"Username: {user_data[1]}", ln=True)  # Username
    pdf.cell(200, 10, txt=f"Registered Email: {user_data[3]}", ln=True)  # Corrected index
    pdf.cell(200, 10, txt=f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)  # Date/Time

    pdf.ln(10)
    pdf.cell(200, 10, txt="Latest Classified Email:", ln=True)
    pdf.cell(200, 10, txt=f"Email: {latest_classification[0]}", ln=True)

    # Only print the message if it's different from the email
    if latest_classification[0] != latest_classification[1]:
        pdf.cell(200, 10, txt=f"Message: {latest_classification[1]}", ln=True)

    # Set color for Spam (Red) and Not Spam (Green)
    if latest_classification[2] == "Spam":
        pdf.set_text_color(255, 0, 0)  # Red
    else:
        pdf.set_text_color(0, 128, 0)  # Green

    pdf.cell(200, 10, txt=f"Result: {latest_classification[2]}", ln=True)

    # Reset text color back to black
    pdf.set_text_color(0, 0, 0)

    # Save report as a PDF file
    filename = f"report_{user_data[1]}.pdf"
    pdf.output(filename)
    return filename


if __name__ == '__main__':
    app.run(debug=True)
