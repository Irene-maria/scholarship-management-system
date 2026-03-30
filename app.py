from flask import Flask, render_template, request, redirect, flash, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"

# DATABASE CONNECTION
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Root123@",
    database="scholarship_db"
)

cursor = db.cursor()

# LOGIN SYSTEM
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            session['user'] = username
            session['role'] = "admin"
            flash("Admin login successful")
            return redirect('/')

        elif username == "user" and password == "user123":
            session['user'] = username
            session['role'] = "user"
            flash("User login successful")
            return redirect('/')

        else:
            flash("Invalid credentials")

    return render_template("login.html")


# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect('/login')


# HOME PAGE
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("SELECT * FROM scholarships")
    scholarships = cursor.fetchall()

    cursor.execute("""
    SELECT s.name, sc.name, a.status, a.application_id
    FROM applications a
    JOIN students s ON a.student_id = s.student_id
    JOIN scholarships sc ON a.scholarship_id = sc.scholarship_id
    """)
    applications = cursor.fetchall()

    return render_template(
        "index.html",
        students=students,
        scholarships=scholarships,
        applications=applications,
        user=session.get('user'),
        role=session.get('role')
    )


# ADD STUDENT
@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.form['name']
    email = request.form['email']
    course = request.form['course']
    income = request.form['income']

    cursor.execute(
        "INSERT INTO students (name, email, course, income) VALUES (%s,%s,%s,%s)",
        (name, email, course, income)
    )
    db.commit()

    flash("Student added successfully!")
    return redirect('/')


# APPLY FOR SCHOLARSHIP
@app.route('/apply', methods=['POST'])
def apply():
    student_id = request.form['student_id']
    scholarship_id = request.form['scholarship_id']

    cursor.execute(
        "INSERT INTO applications (student_id, scholarship_id, status) VALUES (%s,%s,'Pending')",
        (student_id, scholarship_id)
    )
    db.commit()

    flash("Application submitted!")
    return redirect('/')


# DELETE STUDENT
@app.route('/delete_student/<int:id>')
def delete_student(id):
    cursor.execute("DELETE FROM students WHERE student_id=%s", (id,))
    db.commit()

    flash("Student deleted successfully!")
    return redirect('/')


# UPDATE STUDENT
@app.route('/update_student', methods=['POST'])
def update_student():
    id = request.form['id']
    name = request.form['name']

    cursor.execute(
        "UPDATE students SET name=%s WHERE student_id=%s",
        (name, id)
    )
    db.commit()

    flash("Student updated!")
    return redirect('/')


# DELETE SCHOLARSHIP
@app.route('/delete_scholarship/<int:id>')
def delete_scholarship(id):
    cursor.execute("DELETE FROM scholarships WHERE scholarship_id=%s", (id,))
    db.commit()

    flash("Scholarship deleted successfully!")
    return redirect('/')


# DELETE APPLICATION
@app.route('/delete_application/<int:id>')
def delete_application(id):
    cursor.execute("DELETE FROM applications WHERE application_id=%s", (id,))
    db.commit()

    flash("Application deleted successfully!")
    return redirect('/')


# APPROVE APPLICATION
@app.route('/approve/<int:id>')
def approve(id):
    cursor.execute("UPDATE applications SET status='Approved' WHERE application_id=%s", (id,))
    db.commit()

    flash("Application Approved")
    return redirect('/')


# REJECT APPLICATION
@app.route('/reject/<int:id>')
def reject(id):
    cursor.execute("UPDATE applications SET status='Rejected' WHERE application_id=%s", (id,))
    db.commit()

    flash("Application Rejected")
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)