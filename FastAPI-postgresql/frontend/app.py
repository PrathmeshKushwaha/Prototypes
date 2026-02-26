from flask import Flask, render_template, request, redirect, url_for
from services.student_api import get_students, get_student, create_student, update_student, delete_student

app = Flask(__name__)

@app.route("/")
def index():
    return redirect(url_for("students"))

# List students
@app.route("/students")
def students():
    students_list = get_students()
    return render_template("students.html", students=students_list)

# Add student (GET form)
@app.route("/students/new", methods=["GET"])
def add_student_form():
    return render_template("add_student.html")

# Add student (POST form)
@app.route("/students/new", methods=["POST"])
def add_student():
    data = {
        "name": request.form["name"],
        "email": request.form["email"]
    }
    create_student(data)
    return redirect(url_for("students"))

# Edit student (GET form)
@app.route("/students/edit/<int:student_id>", methods=["GET"])
def edit_student_form(student_id):
    student = get_student(student_id)
    return render_template("edit_student.html", student=student)

# Edit student (POST form)
@app.route("/students/edit/<int:student_id>", methods=["POST"])
def edit_student(student_id):
    data = {
        "name": request.form["name"],
        "is_active": request.form["is_active"].lower() == "true"
    }
    update_student(student_id, data)
    return redirect(url_for("students"))

# Delete student
@app.route("/students/delete/<int:student_id>")
def delete_student_route(student_id):
    delete_student(student_id)
    return redirect(url_for("students"))

if __name__ == "__main__":
    app.run(debug=True)
