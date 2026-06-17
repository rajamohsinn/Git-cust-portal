from flask import Flask, jsonify
import requests
import os

app = Flask(__name__)

STUDENT_SERVICE_URL = os.environ.get("STUDENT_SERVICE_URL", "http://student-service:5000")
LMS_SERVICE_URL = os.environ.get("LMS_SERVICE_URL", "http://lms-service:5001")

@app.route('/health')
def health():
    return jsonify({"status": "Exam Service Running"})

@app.route('/exam')
def exam():
    try:
        student_resp = requests.get(f"{STUDENT_SERVICE_URL}/student", timeout=5)
        student_data = student_resp.json()
    except Exception as e:
        student_data = {"error": str(e)}

    try:
        course_resp = requests.get(f"{LMS_SERVICE_URL}/course", timeout=5)
        course_data = course_resp.json()
    except Exception as e:
        course_data = {"error": str(e)}

    return jsonify({
        "exam_id": 101,
        "subject": "Cloud and Distributed Computing",
        "score": 88,
        "grade": "A",
        "student_info": student_data,
        "course_info": course_data
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002)