"""
DataSite Academy - Database Setup (SQLite)
"""
import sqlite3
import json
import os
from datetime import datetime, timedelta
import uuid

DB_PATH = os.path.join(os.path.dirname(__file__), "datasite.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            phone TEXT,
            parent_phone TEXT,
            address TEXT,
            subject TEXT,
            stage TEXT,
            is_active INTEGER DEFAULT 1,
            joined_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Groups table
    c.execute("""
        CREATE TABLE IF NOT EXISTS groups_ (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            stage TEXT,
            teacher_id TEXT,
            teacher_name TEXT,
            room TEXT,
            days TEXT,
            start_time TEXT,
            end_time TEXT,
            max_students INTEGER DEFAULT 15,
            current_students INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users(id)
        )
    """)

    # Enrollments table
    c.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            group_id TEXT NOT NULL,
            enrolled_date TEXT,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY (student_id) REFERENCES users(id),
            FOREIGN KEY (group_id) REFERENCES groups_(id)
        )
    """)

    # Scores table
    c.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            student_name TEXT,
            group_id TEXT,
            group_name TEXT,
            teacher_id TEXT,
            subject TEXT,
            score INTEGER NOT NULL,
            comment TEXT,
            date TEXT,
            lesson_topic TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    """)

    # Payments table
    c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            student_name TEXT,
            teacher_id TEXT,
            teacher_name TEXT,
            subject TEXT,
            month TEXT,
            year INTEGER,
            amount INTEGER,
            status TEXT DEFAULT 'pending',
            paid_date TEXT,
            note TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    """)

    # Teacher payments table
    c.execute("""
        CREATE TABLE IF NOT EXISTS teacher_payments (
            id TEXT PRIMARY KEY,
            teacher_id TEXT NOT NULL,
            teacher_name TEXT,
            subject TEXT,
            type TEXT DEFAULT 'salary',
            month TEXT,
            year INTEGER,
            amount INTEGER,
            paid_date TEXT,
            note TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users(id)
        )
    """)

    # Challenge questions table
    c.execute("""
        CREATE TABLE IF NOT EXISTS challenge_questions (
            id TEXT PRIMARY KEY,
            subject TEXT,
            stage TEXT,
            question TEXT NOT NULL,
            options TEXT,
            correct_answer INTEGER,
            points INTEGER DEFAULT 2,
            created_by TEXT,
            week_number INTEGER,
            year INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Challenge results table
    c.execute("""
        CREATE TABLE IF NOT EXISTS challenge_results (
            id TEXT PRIMARY KEY,
            student_id TEXT NOT NULL,
            student_name TEXT,
            subject TEXT,
            stage TEXT,
            week_number INTEGER,
            year INTEGER,
            total_points INTEGER,
            added_to_score INTEGER DEFAULT 0,
            date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    """)

    # Work plans table
    c.execute("""
        CREATE TABLE IF NOT EXISTS work_plans (
            id TEXT PRIMARY KEY,
            subject TEXT,
            teacher_name TEXT,
            title TEXT NOT NULL,
            description TEXT,
            weeks TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def gen_id():
    return str(uuid.uuid4())[:12]


def seed_db():
    """Seed database with demo data"""
    conn = get_db()
    c = conn.cursor()

    # Check if already seeded
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] > 0:
        conn.close()
        return

    now = datetime.now().isoformat()
    month_ago = (datetime.now() - timedelta(days=30)).isoformat()

    # --- USERS ---
    users = [
        (gen_id(), "Abdullayev Jasur", "director@datasite.uz", "demo123", "director",
         "+998901234567", None, "Toshkent", None, None, 1, month_ago),
        (gen_id(), "Karimov Sardor", "admin@datasite.uz", "demo123", "admin",
         "+998901234568", None, "Toshkent", None, None, 1, month_ago),
        (gen_id(), "Alisher Navoiy", "alisher@datasite.uz", "demo123", "teacher",
         "+998901234569", None, "Toshkent", "IT - Web Dasturlash", None, 1, month_ago),
        (gen_id(), "Nilufar Karimova", "nilufar@datasite.uz", "demo123", "teacher",
         "+998901234570", None, "Toshkent", "Ingliz tili", None, 1, month_ago),
        (gen_id(), "Bobur Aliyev", "bobur@datasite.uz", "demo123", "teacher",
         "+998901234571", None, "Toshkent", "Matematika", None, 1, month_ago),
    ]

    teacher_ids = {}
    user_map = {}
    for u in users:
        c.execute("""INSERT INTO users (id, full_name, email, password_hash, role, phone,
                     parent_phone, address, subject, stage, is_active, joined_date)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", u)
        user_map[u[2]] = u[0]
        if u[4] == 'teacher':
            teacher_ids[u[8]] = (u[0], u[1])

    # Students
    students_data = [
        ("Jasur Toshmatov", "jasur@student.uz", "+998901111111", "+998901111112",
         "Toshkent, Chilonzor", "IT - Web Dasturlash", "Bosqich 1"),
        ("Dilshod Kamolov", "dilshod@student.uz", "+998902222222", "+998902222223",
         "Toshkent, Yunusobod", "IT - Web Dasturlash", "Bosqich 1"),
        ("Shaxlo Mirzayeva", "shaxlo@student.uz", "+998903333333", "+998903333334",
         "Toshkent, Mirzo Ulug'bek", "IT - Web Dasturlash", "Bosqich 2"),
        ("Aziza Rahimova", "aziza@student.uz", "+998904444444", "+998904444445",
         "Toshkent, Sergeli", "Ingliz tili", "Bosqich 1"),
        ("Bobur Ergashev", "bobur.e@student.uz", "+998905555555", "+998905555556",
         "Toshkent, Olmazor", "Ingliz tili", "Bosqich 1"),
        ("Malika Saidova", "malika@student.uz", "+998906666666", "+998906666667",
         "Toshkent, Yakkasaroy", "Ingliz tili", "Bosqich 2"),
        ("Otabek Umarov", "otabek@student.uz", "+998907777777", "+998907777778",
         "Toshkent, Shayxontohur", "Matematika", "Bosqich 1"),
        ("Zulfiya Nosirova", "zulfiya@student.uz", "+998908888888", "+998908888889",
         "Toshkent, Bektemir", "Matematika", "Bosqich 1"),
        ("Kamol Tursunov", "kamol@student.uz", "+998909999999", "+998909999990",
         "Toshkent, Uchtepa", "IT - Web Dasturlash", "Bosqich 1"),
        ("Nodira Xasanova", "nodira@student.uz", "+998900000001", "+998900000002",
         "Toshkent, Mirzo Ulug'bek", "Ingliz tili", "Bosqich 1"),
    ]

    student_ids = []
    for i, s in enumerate(students_data):
        sid = gen_id()
        student_ids.append((sid, s[0], s[5], s[6]))
        join_d = (datetime.now() - timedelta(days=60 - i * 5)).isoformat()
        c.execute("""INSERT INTO users (id, full_name, email, password_hash, role, phone,
                     parent_phone, address, subject, stage, is_active, joined_date)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (sid, s[0], s[1], "demo123", "student", s[2], s[3], s[4], s[5], s[6], 1, join_d))

    # --- GROUPS ---
    groups = [
        (gen_id(), "IT-Web B1-1", "IT - Web Dasturlash", "Bosqich 1",
         teacher_ids["IT - Web Dasturlash"][0], teacher_ids["IT - Web Dasturlash"][1],
         "1-xona", json.dumps(["Dushanba", "Chorshanba", "Juma"]), "09:00", "11:00", 15, 3),
        (gen_id(), "IT-Web B2-1", "IT - Web Dasturlash", "Bosqich 2",
         teacher_ids["IT - Web Dasturlash"][0], teacher_ids["IT - Web Dasturlash"][1],
         "2-xona", json.dumps(["Seshanba", "Payshanba", "Shanba"]), "14:00", "16:00", 15, 1),
        (gen_id(), "English B1-1", "Ingliz tili", "Bosqich 1",
         teacher_ids["Ingliz tili"][0], teacher_ids["Ingliz tili"][1],
         "3-xona", json.dumps(["Dushanba", "Chorshanba", "Juma"]), "11:00", "13:00", 12, 3),
        (gen_id(), "English B2-1", "Ingliz tili", "Bosqich 2",
         teacher_ids["Ingliz tili"][0], teacher_ids["Ingliz tili"][1],
         "3-xona", json.dumps(["Seshanba", "Payshanba"]), "09:00", "11:00", 12, 1),
        (gen_id(), "Math B1-1", "Matematika", "Bosqich 1",
         teacher_ids["Matematika"][0], teacher_ids["Matematika"][1],
         "4-xona", json.dumps(["Seshanba", "Payshanba", "Shanba"]), "09:00", "11:00", 10, 2),
    ]

    group_map = {}
    for g in groups:
        c.execute("""INSERT INTO groups_ (id, name, subject, stage, teacher_id, teacher_name,
                     room, days, start_time, end_time, max_students, current_students)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", g)
        group_map[g[1]] = g[0]

    # --- ENROLLMENTS ---
    enrollment_data = [
        (student_ids[0][0], group_map["IT-Web B1-1"]),
        (student_ids[1][0], group_map["IT-Web B1-1"]),
        (student_ids[8][0], group_map["IT-Web B1-1"]),
        (student_ids[2][0], group_map["IT-Web B2-1"]),
        (student_ids[3][0], group_map["English B1-1"]),
        (student_ids[4][0], group_map["English B1-1"]),
        (student_ids[9][0], group_map["English B1-1"]),
        (student_ids[5][0], group_map["English B2-1"]),
        (student_ids[6][0], group_map["Math B1-1"]),
        (student_ids[7][0], group_map["Math B1-1"]),
    ]

    for e in enrollment_data:
        c.execute("""INSERT INTO enrollments (id, student_id, group_id, enrolled_date, is_active)
                     VALUES (?,?,?,?,?)""", (gen_id(), e[0], e[1], month_ago, 1))

    # --- SCORES ---
    import random
    topics_it = ["HTML asoslari", "CSS Flexbox", "JavaScript o'zgaruvchilar",
                 "DOM manipulatsiya", "React kirish", "API ishlash"]
    topics_eng = ["Grammar review", "Speaking practice", "Reading comprehension",
                  "Writing skills", "Vocabulary", "Listening"]
    topics_math = ["Algebra asoslari", "Geometriya", "Trigonometriya", "Statistika"]

    for sid, sname, subj, stage in student_ids:
        topics = topics_it if "IT" in subj else (topics_eng if "Ingliz" in subj else topics_math)
        grp = None
        grp_name = None
        for gname, gid in group_map.items():
            for ed in enrollment_data:
                if ed[0] == sid and ed[1] == gid:
                    grp = gid
                    grp_name = gname
                    break
        if not grp:
            continue

        tid = teacher_ids.get(subj, (None, None))

        for j in range(random.randint(4, 8)):
            score_val = random.choice([-2, -1, 1, 2, 3, 3, 4, 5, 5])
            date_d = (datetime.now() - timedelta(days=random.randint(1, 45))).isoformat()
            c.execute("""INSERT INTO scores (id, student_id, student_name, group_id, group_name,
                         teacher_id, subject, score, comment, date, lesson_topic)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                      (gen_id(), sid, sname, grp, grp_name,
                       tid[0], subj, score_val, random.choice(["Yaxshi", "Zo'r", "Davom eting", ""]),
                       date_d, random.choice(topics)))

    # --- PAYMENTS ---
    months_uz = ["Yanvar", "Fevral", "Mart", "Aprel"]
    for sid, sname, subj, stage in student_ids:
        tid = teacher_ids.get(subj, (None, ""))
        for mi, m in enumerate(months_uz):
            status = random.choice(["paid", "paid", "paid", "pending", "overdue"])
            paid_d = (datetime.now() - timedelta(days=(3 - mi) * 30)).isoformat() if status == "paid" else None
            c.execute("""INSERT INTO payments (id, student_id, student_name, teacher_id, teacher_name,
                         subject, month, year, amount, status, paid_date)
                         VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                      (gen_id(), sid, sname, tid[0], tid[1],
                       subj, m, 2024, random.choice([400000, 500000, 600000]),
                       status, paid_d))

    # --- TEACHER PAYMENTS ---
    for subj, (tid, tname) in teacher_ids.items():
        for mi, m in enumerate(months_uz[:3]):
            c.execute("""INSERT INTO teacher_payments (id, teacher_id, teacher_name, subject,
                         type, month, year, amount, paid_date)
                         VALUES (?,?,?,?,?,?,?,?,?)""",
                      (gen_id(), tid, tname, subj, "salary", m, 2024,
                       random.choice([3000000, 3500000, 4000000]),
                       (datetime.now() - timedelta(days=(2 - mi) * 30)).isoformat()))

    # --- CHALLENGE QUESTIONS ---
    it_questions = [
        ("HTML da rasmni qo'shish uchun qaysi teg ishlatiladi?",
         json.dumps(["<img>", "<image>", "<picture>", "<src>"]), 0),
        ("CSS da elementni markazga qo'yish uchun qaysi xususiyat ishlatiladi?",
         json.dumps(["text-align: center", "margin: auto", "align: center", "center: true"]), 1),
        ("JavaScript da o'zgaruvchi e'lon qilish uchun qaysi kalit so'z ishlatiladi?",
         json.dumps(["var", "let", "const", "Hammasi to'g'ri"]), 3),
        ("React da komponent yaratish uchun nima ishlatiladi?",
         json.dumps(["function", "class", "Ikkalasi ham", "module"]), 2),
        ("CSS Flexbox da asosiy o'q bo'yicha elementlarni joylashtirish xususiyati?",
         json.dumps(["align-items", "justify-content", "flex-direction", "flex-wrap"]), 1),
    ]
    eng_questions = [
        ("Which tense is used for actions happening now?",
         json.dumps(["Simple Past", "Present Continuous", "Future Perfect", "Past Perfect"]), 1),
        ("Choose the correct form: She ___ to school every day.",
         json.dumps(["go", "goes", "going", "gone"]), 1),
        ("What is the plural of 'child'?",
         json.dumps(["childs", "childrens", "children", "childes"]), 2),
    ]

    t_it = teacher_ids.get("IT - Web Dasturlash", (None,))
    t_eng = teacher_ids.get("Ingliz tili", (None,))
    for q, opts, correct in it_questions:
        c.execute("""INSERT INTO challenge_questions (id, subject, stage, question, options,
                     correct_answer, points, created_by, week_number, year, is_active)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                  (gen_id(), "IT - Web Dasturlash", "Bosqich 1", q, opts, correct, 2,
                   t_it[0], 14, 2024, 1))
    for q, opts, correct in eng_questions:
        c.execute("""INSERT INTO challenge_questions (id, subject, stage, question, options,
                     correct_answer, points, created_by, week_number, year, is_active)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                  (gen_id(), "Ingliz tili", "Bosqich 1", q, opts, correct, 2,
                   t_eng[0], 14, 2024, 1))

    # --- WORK PLANS ---
    wp_it = {
        "subject": "IT - Web Dasturlash",
        "teacher_name": teacher_ids["IT - Web Dasturlash"][1],
        "title": "Web Dasturlash Bosqich 1 — O'quv Rejasi",
        "description": "HTML, CSS va JavaScript asoslarini o'rganish",
        "weeks": json.dumps([
            {"week": 1, "title": "HTML Asoslari", "description": "Teglar, atributlar, semantik HTML", "resources": "MDN Web Docs"},
            {"week": 2, "title": "CSS Asoslari", "description": "Selektor, rang, font, box model", "resources": "CSS-Tricks"},
            {"week": 3, "title": "CSS Flexbox & Grid", "description": "Layout tizimi", "resources": "Flexbox Froggy"},
            {"week": 4, "title": "JavaScript Kirish", "description": "O'zgaruvchilar, turlar, operatorlar", "resources": "JavaScript.info"},
            {"week": 5, "title": "JS Funksiyalar", "description": "Funksiya turlari, scope, closure", "resources": "FreeCodeCamp"},
            {"week": 6, "title": "DOM Manipulatsiya", "description": "querySelector, eventListener", "resources": "MDN DOM API"},
            {"week": 7, "title": "API va Fetch", "description": "REST API, fetch(), async/await", "resources": "Postman"},
            {"week": 8, "title": "Yakuniy Loyiha", "description": "To'liq veb sayt yaratish", "resources": "GitHub"},
        ])
    }
    c.execute("""INSERT INTO work_plans (id, subject, teacher_name, title, description, weeks,
                 is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?)""",
              (gen_id(), wp_it["subject"], wp_it["teacher_name"], wp_it["title"],
               wp_it["description"], wp_it["weeks"], 1, now, now))

    wp_eng = {
        "subject": "Ingliz tili",
        "teacher_name": teacher_ids["Ingliz tili"][1],
        "title": "English Level 1 — Curriculum",
        "description": "Elementary English skills",
        "weeks": json.dumps([
            {"week": 1, "title": "Greetings & Introductions", "description": "Basic phrases", "resources": "Headway Book"},
            {"week": 2, "title": "Present Simple", "description": "Daily routines", "resources": "Grammar in Use"},
            {"week": 3, "title": "Vocabulary Building", "description": "Family, home, food", "resources": "Quizlet"},
            {"week": 4, "title": "Present Continuous", "description": "Actions happening now", "resources": "Grammar in Use"},
        ])
    }
    c.execute("""INSERT INTO work_plans (id, subject, teacher_name, title, description, weeks,
                 is_active, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?)""",
              (gen_id(), wp_eng["subject"], wp_eng["teacher_name"], wp_eng["title"],
               wp_eng["description"], wp_eng["weeks"], 1, now, now))

    conn.commit()
    conn.close()
    print("Database seeded successfully!")


if __name__ == "__main__":
    init_db()
    seed_db()
