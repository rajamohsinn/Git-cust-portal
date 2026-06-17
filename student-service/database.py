import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'university.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT,
            email TEXT,
            is_active INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            credits INTEGER DEFAULT 3,
            instructor TEXT
        );

        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            course_id INTEGER,
            enrolled_date TEXT DEFAULT CURRENT_DATE,
            FOREIGN KEY(student_id) REFERENCES users(id),
            FOREIGN KEY(course_id) REFERENCES courses(id)
        );

        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            course_id INTEGER,
            marks INTEGER,
            grade TEXT,
            FOREIGN KEY(student_id) REFERENCES users(id),
            FOREIGN KEY(course_id) REFERENCES courses(id)
        );

        CREATE TABLE IF NOT EXISTS datesheets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER,
            exam_date TEXT,
            exam_time TEXT,
            venue TEXT,
            FOREIGN KEY(course_id) REFERENCES courses(id)
        );
    ''')

    # Seed admin
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role, full_name, email) VALUES (?,?,?,?,?)",
                  ('admin', 'admin123', 'admin', 'System Admin', 'admin@cust.edu.pk'))

    # Seed students
    students = [
        ('BCPE223036', 'cust1234', 'student', 'Raja Mohsin Arshad', 's2023036@cust.edu.pk'),
        ('BCPE223001', 'cust1234', 'student', 'Ali Hassan', 's2023001@cust.edu.pk'),
        ('BCPE223002', 'cust1234', 'student', 'Sara Khan', 's2023002@cust.edu.pk'),
    ]
    for s in students:
        c.execute("SELECT * FROM users WHERE username=?", (s[0],))
        if not c.fetchone():
            c.execute("INSERT INTO users (username, password, role, full_name, email) VALUES (?,?,?,?,?)", s)

    # Seed courses
    courses = [
        ('CPE4541', 'Cloud and Distributed Computing', 3, 'Dr. Waseem Abbas'),
        ('CPE4321', 'Operating Systems', 3, 'Dr. Ahmad Ali'),
        ('CPE4412', 'Computer Networks', 3, 'Engr. Amir Habib'),
        ('CPE4231', 'Database Systems', 3, 'Dr. Fatima Malik'),
    ]
    for course in courses:
        c.execute("SELECT * FROM courses WHERE code=?", (course[0],))
        if not c.fetchone():
            c.execute("INSERT INTO courses (code, name, credits, instructor) VALUES (?,?,?,?)", course)

    conn.commit()
    conn.close()