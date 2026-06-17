from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/course')
def course():
    return jsonify({
        "course_id": 101,
        "course_name": "Cloud Computing",
        "instructor": "CUST Faculty"
    })

@app.route('/health')
def health():
    return jsonify({"status": "LMS Service Running"})

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5001)