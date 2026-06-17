import sqlite3

DB_PATH = 'project.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Enhanced Users Table (with Status and Profile details)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            role TEXT NOT NULL,
            status TEXT DEFAULT 'Active'
        )''')
    
    # 2. Courses Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            name TEXT NOT NULL
        )''')
    
    # 3. Enrollments Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            course_id INTEGER,
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE,
            FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE,
            UNIQUE(username, course_id)
        )''')

    # 4. Results Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            course_name TEXT,
            marks INTEGER,
            grade TEXT,
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
        )''')

    # 5. Date Sheet Table (Exam Schedule)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS datesheet (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT UNIQUE,
            exam_date TEXT NOT NULL,
            exam_time TEXT NOT NULL
        )''')
    
    # Seed Initial Accounts
    cursor.execute("INSERT OR IGNORE INTO users VALUES ('bcpe223036', 'cust1234', 'Student User', 'bcpe223036@cust.edu.pk', '0300-1234567', 'student', 'Active')")
    cursor.execute("INSERT OR IGNORE INTO users VALUES ('admin', 'admin123', 'System Administrator', 'admin@cust.edu.pk', '051-111222333', 'admin', 'Active')")
    
    # Seed Baseline Courses
    default_courses = [
        ("CPE4541", "Cloud and Distributed Computing Lab"),
        ("CPE4513", "Advanced Computer Architecture"),
        ("SE3133", "Network Security")
    ]
    cursor.executemany("INSERT OR IGNORE INTO courses (code, name) VALUES (?, ?)", default_courses)
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()