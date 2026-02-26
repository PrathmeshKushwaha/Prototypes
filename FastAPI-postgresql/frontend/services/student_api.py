import requests

BASE_URL = "http://127.0.0.1:8000"  # FastAPI backend

# Fetch all students
def get_students():
    resp = requests.get(f"{BASE_URL}/students")
    resp.raise_for_status()
    return resp.json()

# Fetch single student by ID
def get_student(student_id):
    resp = requests.get(f"{BASE_URL}/students/{student_id}")
    resp.raise_for_status()
    return resp.json()

# Create student
def create_student(data):
    resp = requests.post(f"{BASE_URL}/students", json=data)
    resp.raise_for_status()
    return resp.json()

# Update student
def update_student(student_id, data):
    resp = requests.put(f"{BASE_URL}/students/{student_id}", json=data)
    resp.raise_for_status()
    return resp.json()

# Delete student
def delete_student(student_id):
    resp = requests.delete(f"{BASE_URL}/students/{student_id}")
    return resp.status_code == 204
