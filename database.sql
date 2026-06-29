-- ============================================================================
-- HIRESENSE AI ULTRA — ENTERPRISE DATABASE SCHEMA
-- ============================================================================

CREATE DATABASE IF NOT EXISTS hiresense_ai_ultra;
USE hiresense_ai_ultra;

-- Users
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(180) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    avatar_url VARCHAR(255),
    role ENUM('candidate','recruiter','admin') DEFAULT 'candidate',
    xp INT DEFAULT 0,
    level INT DEFAULT 1,
    streak INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Resumes
CREATE TABLE resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_type ENUM('pdf','docx') NOT NULL,
    ats_score DECIMAL(5,2),
    strength_score DECIMAL(5,2),
    industry_match DECIMAL(5,2),
    job_match DECIMAL(5,2),
    summary TEXT,
    improvements JSON,
    missing_skills JSON,
    missing_keywords JSON,
    grammar_issues JSON,
    formatting_issues JSON,
    suggested_skills JSON,
    suggested_certs JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Interviews
CREATE TABLE interviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    resume_id INT NULL,
    mode ENUM('hr','technical','behavioral','managerial','coding') NOT NULL,
    company VARCHAR(100),
    difficulty ENUM('easy','medium','hard','faang') DEFAULT 'medium',
    status ENUM('scheduled','in_progress','completed','abandoned') DEFAULT 'scheduled',
    technical_score DECIMAL(5,2),
    communication_score DECIMAL(5,2),
    confidence_score DECIMAL(5,2),
    leadership_score DECIMAL(5,2),
    problem_solving_score DECIMAL(5,2),
    recommendation ENUM('strong_hire','hire','borderline','reject'),
    experience_level VARCHAR(50),
    expected_salary_range VARCHAR(100),
    suitable_roles JSON,
    feedback TEXT,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL
);

-- Interview Messages (conversational history)
CREATE TABLE interview_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    interview_id INT NOT NULL,
    role ENUM('ai','user') NOT NULL,
    content TEXT NOT NULL,
    sentiment VARCHAR(30),
    confidence DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (interview_id) REFERENCES interviews(id) ON DELETE CASCADE
);

-- Coding Submissions
CREATE TABLE coding_submissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    interview_id INT NOT NULL,
    language ENUM('python','java','javascript','cpp') NOT NULL,
    code LONGTEXT NOT NULL,
    correctness BOOLEAN DEFAULT FALSE,
    time_complexity VARCHAR(50),
    space_complexity VARCHAR(50),
    code_quality_score DECIMAL(5,2),
    test_results JSON,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (interview_id) REFERENCES interviews(id) ON DELETE CASCADE
);

-- Career Roadmaps
CREATE TABLE roadmaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    track VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    milestones JSON,
    weekly_plan JSON,
    skill_gaps JSON,
    recommended_courses JSON,
    recommended_projects JSON,
    recommended_certs JSON,
    progress DECIMAL(5,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Achievements / Badges
CREATE TABLE achievements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    badge_key VARCHAR(50) NOT NULL,
    badge_name VARCHAR(100) NOT NULL,
    badge_icon VARCHAR(50),
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_user_badge (user_id, badge_key)
);

-- Activity Logs
CREATE TABLE activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    action VARCHAR(100) NOT NULL,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Default Admin
INSERT INTO users (full_name, email, password_hash, role) VALUES
('System Admin', 'admin@hiresense.ai',
 '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36Kz0dI/A.S7v2Dti3eC/lC',
 'admin');
-- Password: admin123