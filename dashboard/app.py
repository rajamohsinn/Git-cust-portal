from flask import Flask, render_template, request, redirect, url_for, session, flash
import database

app = Flask(__name__)
app.secret_key = "super_secret_cloud_key"

database.init_db()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip().lower()
        password = request.form['password'].strip()
        
        conn = database.get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        
        if user:
            if user['status'] == 'Suspended':
                return "<h3 style='color:red; text-align:center; margin-top:50px;'>Your account has been suspended by Administration.</h3><a href='/login'>Go Back</a>"
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            return redirect(url_for('admin_portal') if user['role'] == 'admin' else url_for('student_portal'))
        else:
            return "<h3>Invalid Credentials. <a href='/login'>Try Again</a></h3>"
            
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Login</title><style>body{font-family:Arial; background:#f4f6f9; display:flex; justify-content:center; align-items:center; height:100vh; margin:0;}.card{background:white; padding:30px; border-radius:8px; box-shadow:0 4px 12px rgba(0,0,0,0.1); width:300px;}input{width:100%; padding:10px; margin:10px 0; border:1px solid #ccc; border-radius:4px; box-sizing:border-box;}button{width:100%; background:#2c3e50; color:white; padding:10px; border:none; border-radius:4px; cursor:pointer;}</style></head>
    <body><div class="card"><h2>CUST Portal Login</h2><form method="POST"><input type="text" name="username" placeholder="Username" required><input type="password" name="password" placeholder="Password" required><button type="submit">Login</button></form></div></body>
    </html>
    '''

# ==================== STUDENT ROUTES ====================
@app.route('/portal', methods=['GET', 'POST'])
def student_portal():
    if 'username' not in session or session['role'] != 'student':
        return redirect(url_for('login'))
        
    username = session['username']
    conn = database.get_db_connection()
    
    if request.method == 'POST':  # Profile Update Request
        email = request.form.get('email')
        phone = request.form.get('phone')
        conn.execute('UPDATE users SET email = ?, phone = ? WHERE username = ?', (email, phone, username))
        conn.commit()
        
    profile = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    results = conn.execute('SELECT * FROM results WHERE username = ?', (username,)).fetchall()
    datesheet = conn.execute('SELECT * FROM datesheet').fetchall()
    enrolled = conn.execute('SELECT courses.id, courses.code, courses.name FROM courses JOIN enrollments ON courses.id = enrollments.course_id WHERE enrollments.username = ?', (username,)).fetchall()
    
    enrolled_ids = [r['id'] for r in enrolled]
    available_courses = [c for c in conn.execute('SELECT * FROM courses').fetchall() if c['id'] not in enrolled_ids]
    
    conn.close()
    return render_template('portal.html', profile=profile, results=results, datesheet=datesheet, enrolled=enrolled, available_courses=available_courses)

@app.route('/enroll', methods=['POST'])
def enroll():
    if 'username' not in session: return redirect(url_for('login'))
    course_id = request.form.get('course_id')
    conn = database.get_db_connection()
    conn.execute('INSERT OR IGNORE INTO enrollments (username, course_id) VALUES (?, ?)', (session['username'], course_id))
    conn.commit()
    conn.close()
    return redirect(url_for('student_portal'))

# ==================== ADMIN ROUTES ====================
@app.route('/admin')
def admin_portal():
    if 'username' not in session or session['role'] != 'admin': return redirect(url_for('login'))
    conn = database.get_db_connection()
    
    students = conn.execute("SELECT * FROM users WHERE role='student'").fetchall()
    courses = conn.execute("SELECT * FROM courses").fetchall()
    datesheet = conn.execute("SELECT * FROM datesheet").fetchall()
    results = conn.execute("SELECT * FROM results").fetchall()
    
    enrollments = conn.execute('''
        SELECT enrollments.id, enrollments.username, courses.name as course_name 
        FROM enrollments JOIN courses ON enrollments.course_id = courses.id
    ''').fetchall()
    
    # Audit Analytics metrics
    metrics = {
        "students_count": len(students),
        "courses_count": len(courses),
        "enrollments_count": len(enrollments)
    }
    
    conn.close()
    return render_template('admin.html', students=students, courses=courses, datesheet=datesheet, results=results, enrollments=enrollments, metrics=metrics)

# Student Management Endpoints
@app.route('/admin/student', methods=['POST'])
def manage_student():
    action = request.form.get('action')
    username = request.form.get('username').strip().lower()
    conn = database.get_db_connection()
    
    if action == 'create':
        conn.execute('INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?, ?, "student", "Active")',
                     (username, request.form.get('password'), request.form.get('full_name'), request.form.get('email'), request.form.get('phone')))
    elif action == 'update':
        conn.execute('UPDATE users SET full_name=?, email=?, phone=? WHERE username=?', 
                     (request.form.get('full_name'), request.form.get('email'), request.form.get('phone'), username))
    elif action == 'delete':
        conn.execute('DELETE FROM users WHERE username=?', (username,))
    elif action == 'suspend':
        conn.execute('UPDATE users SET status="Suspended" WHERE username=?', (username,))
    elif action == 'activate':
        conn.execute('UPDATE users SET status="Active" WHERE username=?', (username,))
        
    conn.commit()
    conn.close()
    return redirect(url_for('admin_portal'))

# Course Management Endpoints
@app.route('/admin/course', methods=['POST'])
def manage_course():
    action = request.form.get('action')
    course_id = request.form.get('id')
    conn = database.get_db_connection()
    
    if action == 'create':
        conn.execute('INSERT OR IGNORE INTO courses (code, name) VALUES (?, ?)', (request.form.get('code'), request.form.get('name')))
    elif action == 'update':
        conn.execute('UPDATE courses SET code=?, name=? WHERE id=?', (request.form.get('code'), request.form.get('name'), course_id))
    elif action == 'delete':
        conn.execute('DELETE FROM courses WHERE id=?', (course_id,))
        
    conn.commit()
    conn.close()
    return redirect(url_for('admin_portal'))

# Manual Administration Registration Controls
@app.route('/admin/enrollment', methods=['POST'])
def manage_enrollment():
    action = request.form.get('action')
    conn = database.get_db_connection()
    if action == 'assign':
        conn.execute('INSERT OR IGNORE INTO enrollments (username, course_id) VALUES (?, ?)', (request.form.get('username'), request.form.get('course_id')))
    elif action == 'withdraw':
        conn.execute('DELETE FROM enrollments WHERE id=?', (request.form.get('id'),))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_portal'))

# Datesheet Schedule Management Endpoints
@app.route('/admin/datesheet', methods=['POST'])
def manage_datesheet():
    action = request.form.get('action')
    conn = database.get_db_connection()
    if action == 'create':
        conn.execute('INSERT OR IGNORE INTO datesheet (course_name, exam_date, exam_time) VALUES (?, ?, ?)', (request.form.get('course_name'), request.form.get('exam_date'), request.form.get('exam_time')))
    elif action == 'delete':
        conn.execute('DELETE FROM datesheet WHERE id=?', (request.form.get('id'),))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_portal'))

# Grade Book Management Endpoints
@app.route('/admin/result', methods=['POST'])
def manage_result():
    action = request.form.get('action')
    conn = database.get_db_connection()
    if action == 'upload':
        conn.execute('INSERT INTO results (username, course_name, marks, grade) VALUES (?, ?, ?, ?)', (request.form.get('username'), request.form.get('course_name'), request.form.get('marks'), request.form.get('grade')))
    elif action == 'delete':
        conn.execute('DELETE FROM results WHERE id=?', (request.form.get('id'),))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_portal'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)