from flask import Flask, render_template, request, redirect, jsonify, send_file
import sqlite3
from datetime import datetime
import csv

app = Flask(__name__)
DATABASE = 'database.db'
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS Feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            rating INTEGER,
            comments TEXT,
            date_submitted TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit-feedback', methods=['POST'])
def submit_feedback():
    name = request.form['name']
    email = request.form['email']
    rating = request.form['rating']
    comments = request.form['comments']
    date_submitted = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO Feedback (name, email, rating, comments, date_submitted) VALUES (?, ?, ?, ?, ?)",
        (name, email, rating, comments, date_submitted)
    )
    conn.commit()
    conn.close()

    return redirect('/')

@app.route('/admin-dashboard')
def admin_dashboard():
    conn = get_db_connection()
    feedbacks = conn.execute("SELECT * FROM Feedback").fetchall()
    conn.close()

    total = len(feedbacks)
    avg_rating = round(sum(int(f['rating']) for f in feedbacks) / total, 2) if total > 0 else 0

    return render_template(
        'admin.html',
        feedbacks=feedbacks,
        total=total,
        avg_rating=avg_rating
    )

@app.route('/api/feedback')
def api_feedback():
    conn = get_db_connection()
    data = conn.execute("SELECT * FROM Feedback").fetchall()
    conn.close()
    return jsonify([dict(row) for row in data])

@app.route('/export-csv')
def export_csv():
    conn = get_db_connection()
    data = conn.execute("SELECT * FROM Feedback").fetchall()
    conn.close()

    with open('feedback.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID', 'Name', 'Email', 'Rating', 'Comments', 'Date'])
        for row in data:
            writer.writerow(row)

    return send_file('feedback.csv', as_attachment=True)
@app.route('/clear-data', methods=['POST'])
def clear_data():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Feedback")
    conn.commit()
    conn.close()
    return redirect('/admin-dashboard')


if __name__ == '__main__':
    app.run(debug=True)
