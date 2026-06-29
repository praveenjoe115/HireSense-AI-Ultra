"""
Database Setup Script for HireSense AI Ultra (SQLite Version)
Run this once to create the database file and tables.
"""
import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_NAME = "hiresense.db"

def setup_database():
    print("🚀 Setting up HireSense AI Ultra Database (SQLite)...")
    print(f" Database file will be created at: {os.path.abspath(DB_NAME)}")
    print("-" * 50)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    tables = [
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            avatar_url TEXT,
            role TEXT DEFAULT 'candidate',
            xp INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            streak INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_type TEXT NOT NULL,
            ats_score REAL,
            strength_score REAL,
            industry_match REAL,
            job_match REAL,
            summary TEXT,
            improvements TEXT,
            missing_skills TEXT,
            missing_keywords TEXT,
            grammar_issues TEXT,
            formatting_issues TEXT,
            suggested_skills TEXT,
            suggested_certs TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS interviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            resume_id INTEGER,
            mode TEXT NOT NULL,
            company TEXT,
            difficulty TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'scheduled',
            technical_score REAL,
            communication_score REAL,
            confidence_score REAL,
            leadership_score REAL,
            problem_solving_score REAL,
            recommendation TEXT,
            experience_level TEXT,
            expected_salary_range TEXT,
            suitable_roles TEXT,
            feedback TEXT,
            started_at DATETIME,
            completed_at DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL
        )""",
        """CREATE TABLE IF NOT EXISTS interview_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            sentiment TEXT,
            confidence REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (interview_id) REFERENCES interviews(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS roadmaps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            track TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            milestones TEXT,
            weekly_plan TEXT,
            skill_gaps TEXT,
            recommended_courses TEXT,
            recommended_projects TEXT,
            recommended_certs TEXT,
            progress REAL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )""",
        """CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            badge_key TEXT NOT NULL,
            badge_name TEXT NOT NULL,
            badge_icon TEXT,
            unlocked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE (user_id, badge_key)
        )""",
        """CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            details TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )"""
    ]
    
    for table_sql in tables:
        try:
            cursor.execute(table_sql)
            table_name = table_sql.split('TABLE IF NOT EXISTS ')[1].split(' ')[0].strip('`')
            print(f"✅ Table '{table_name}' created/verified")
        except Exception as e:
            print(f"❌ Error creating table: {e}")
    
    # Create default admin
    try:
        cursor.execute("SELECT id FROM users WHERE email=?", ("admin@hiresense.ai",))
        if not cursor.fetchone():
            cursor.execute("""INSERT INTO users (full_name, email, password_hash, role) 
                VALUES (?, ?, ?, ?)""", 
                ("System Admin", "admin@hiresense.ai", generate_password_hash("admin123"), "admin"))
            print("✅ Default admin created (admin@hiresense.ai / admin123)")
        else:
            print("ℹ️ Default admin already exists.")
    except Exception as e:
        print(f"⚠️ Admin creation note: {e}")
    
    conn.commit()
    conn.close()
    print("-" * 50)
    print("✅ Database setup complete!")
    print("🎉 You can now run: python app.py")

if __name__ == "__main__":
    setup_database()