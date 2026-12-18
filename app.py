from flask import Flask, render_template, request,redirect,url_for,session
from database import create_table
import sqlite3
import os
import csv
from io import StringIO
from flask import make_response

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
create_table()
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-only-secret"
)

ADMIN_PASSWORD = os.environ.get(
    "ADMIN_PASSWORD",
    "SetYourOwnLocalPassword"
)

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/contact', methods=['POST'])
def contact():

    name = request.form.get('name')
    email = request.form.get('email')
    subject = request.form.get('subject')
    message = request.form.get('message')

    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "portfolio.db")
    )

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO contacts (name, email, subject, message, created_at)
        VALUES (?, ?, ?, ?, datetime('now'))
    """, (name, email, subject, message))

    conn.commit()
    conn.close()

    return """
    <h1>Thank You!</h1>
    <p>Your message has been saved successfully.</p>
    <a href="/">Back to Portfolio</a>
    """
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':
        password = request.form.get('password')

        if password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))

        return "Incorrect Password! Try Again."

    return render_template('admin_login.html')


@app.route('/admin/dashboard')
def admin_dashboard():

    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "portfolio.db")
    )

    cursor = conn.cursor()

    # Get all contact messages
    cursor.execute("SELECT * FROM contacts ORDER BY id DESC")
    contacts = cursor.fetchall()

    # Get today's message count
    cursor.execute("""
        SELECT COUNT(*) FROM contacts
        WHERE date(created_at) = date('now', 'localtime')
    """)

    today_messages = cursor.fetchone()[0]

    # Get total message count
    total_messages = len(contacts)

    conn.close()

    return render_template(
        'admin_dashboard.html',
        contacts=contacts,
        today_messages=today_messages,
        total_messages=total_messages
    )


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))
@app.route('/admin/delete/<int:contact_id>', methods=['POST'])
def delete_contact(contact_id):

    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "portfolio.db")
    )

    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM contacts WHERE id = ?",
        (contact_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/export')
def export_contacts():

    if not session.get('admin'):
        return redirect(url_for('admin_login'))

    conn = sqlite3.connect(
        os.path.join(BASE_DIR, "portfolio.db")
    )

    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, email, subject, message, created_at
        FROM contacts
        ORDER BY id DESC
    """)

    contacts = cursor.fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID", "Name", "Email",
        "Subject", "Message", "Date"
    ])

    writer.writerows(contacts)

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = (
        "attachment; filename=contact_messages.csv"
    )

    response.headers["Content-Type"] = "text/csv"

    return response


if __name__ == '__main__':
    app.run(debug=False)

    