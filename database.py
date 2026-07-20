import sqlite3
import os

# Delete old database (only while developing)
if os.path.exists("database.db"):
    os.remove("database.db")

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# ==========================
# Users Table
# ==========================
cursor.execute("""
CREATE TABLE users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# ==========================
# Subjects Table
# ==========================
cursor.execute("""
CREATE TABLE subjects(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject_name TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ==========================
# Syllabus Table
# ==========================
cursor.execute("""
CREATE TABLE syllabus(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    module_name TEXT NOT NULL,
    topic_name TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    estimated_hours INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(subject_id) REFERENCES subjects(id)
)
""")

# ==========================
# Study Plan Table
# ==========================
cursor.execute("""
CREATE TABLE study_plan(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    topic_name TEXT NOT NULL,
    study_date TEXT NOT NULL,
    study_hours INTEGER NOT NULL,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(subject_id) REFERENCES subjects(id)
)
""")

# ==========================
# Progress Table
# ==========================
cursor.execute("""
CREATE TABLE progress(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject_id INTEGER,
    completed_topics INTEGER DEFAULT 0,
    total_topics INTEGER DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(subject_id) REFERENCES subjects(id)
)
""")

# ==========================
# Revision Notes Table
# ==========================
cursor.execute("""
CREATE TABLE revision_notes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject_id INTEGER,
    topic_name TEXT,
    notes TEXT,
    revised INTEGER DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(subject_id) REFERENCES subjects(id)
)
""")

conn.commit()
conn.close()

print("Database Created Successfully!")