from flask import Flask, jsonify
import requests

app = Flask(__name__)

@app.route('/student')
def student():
    return jsonify({
        "student_id": "BCPE223036",
        "name": "Mohsin",
        "department": "ECE",
        "semester": 6
    })

@app.route('/health')
def health():
    return jsonify({"status": "Student Service Running"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)