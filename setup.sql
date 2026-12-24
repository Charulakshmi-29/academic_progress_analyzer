-- ============================================================
-- Academic Progress Analyzer - Database Setup Script
-- Run this file ONCE before starting the application
-- ============================================================

-- Create and select the database
CREATE DATABASE IF NOT EXISTS academic_progress_analyzer;
USE academic_progress_analyzer;

-- ============================================================
-- DDL: TABLE DEFINITIONS
-- ============================================================

-- 1. Students table
CREATE TABLE IF NOT EXISTS students (
    student_id    INT           PRIMARY KEY AUTO_INCREMENT,
    name          VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    goal          VARCHAR(255),
    registered_at TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- 2. Mentors table
CREATE TABLE IF NOT EXISTS mentors (
    mentor_id        INT          PRIMARY KEY AUTO_INCREMENT,
    name             VARCHAR(100) NOT NULL,
    domain           VARCHAR(100),
    experience_years INT          DEFAULT 0
);

-- 3. Roadmaps table (linked to mentor)
CREATE TABLE IF NOT EXISTS roadmaps (
    roadmap_id     INT           PRIMARY KEY AUTO_INCREMENT,
    title          VARCHAR(200)  NOT NULL,
    goal           VARCHAR(255),
    duration_weeks INT           DEFAULT 4,
    mentor_id      INT,
    FOREIGN KEY (mentor_id) REFERENCES mentors(mentor_id)
        ON DELETE SET NULL
);

-- 4. Phases table (linked to roadmap)
CREATE TABLE IF NOT EXISTS phases (
    phase_id     INT           PRIMARY KEY AUTO_INCREMENT,
    roadmap_id   INT           NOT NULL,
    phase_number INT           NOT NULL,
    phase_name   VARCHAR(200)  NOT NULL,
    description  TEXT,
    FOREIGN KEY (roadmap_id) REFERENCES roadmaps(roadmap_id)
        ON DELETE CASCADE
);

-- 5. Tasks table (linked to phase)
CREATE TABLE IF NOT EXISTS tasks (
    task_id          INT          PRIMARY KEY AUTO_INCREMENT,
    phase_id         INT          NOT NULL,
    task_name        VARCHAR(200) NOT NULL,
    task_description TEXT,
    FOREIGN KEY (phase_id) REFERENCES phases(phase_id)
        ON DELETE CASCADE
);

-- 6. Roadmap Selection table (student picks a roadmap)
CREATE TABLE IF NOT EXISTS roadmap_selection (
    selection_id INT       PRIMARY KEY AUTO_INCREMENT,
    student_id   INT       NOT NULL,
    roadmap_id   INT       NOT NULL,
    selected_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE,
    FOREIGN KEY (roadmap_id) REFERENCES roadmaps(roadmap_id)
        ON DELETE CASCADE
);

-- 7. Progress table (tracks per-task status per student)
CREATE TABLE IF NOT EXISTS progress (
    progress_id INT         PRIMARY KEY AUTO_INCREMENT,
    student_id  INT         NOT NULL,
    task_id     INT         NOT NULL,
    status      ENUM('pending', 'in_progress', 'completed') DEFAULT 'pending',
    updated_at  TIMESTAMP   DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_task (student_id, task_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id)
        ON DELETE CASCADE
);

-- ============================================================
-- DML: SAMPLE DATA
-- ============================================================

-- Insert Mentors
INSERT INTO mentors (name, domain, experience_years) VALUES
    ('Dr. Ananya Sharma',  'Data Science & Machine Learning', 8),
    ('Prof. Rakesh Gupta', 'Web Development & Cloud',         6);

-- Insert Roadmaps
INSERT INTO roadmaps (title, goal, duration_weeks, mentor_id) VALUES
    ('Data Science Fundamentals',       'Build core skills for data analysis and ML',        10, 1),
    ('Full Stack Web Development',      'Become a job-ready full stack developer',           12, 2),
    ('Machine Learning Engineering',    'Apply ML to real-world production systems',         14, 1);

-- ========================
-- Phases for Roadmap 1: Data Science Fundamentals
-- ========================
INSERT INTO phases (roadmap_id, phase_number, phase_name, description) VALUES
    (1, 1, 'Python & Statistics Basics',
        'Cover Python programming fundamentals and essential statistics concepts'),
    (1, 2, 'Data Wrangling & Visualization',
        'Learn pandas, NumPy, matplotlib and seaborn for EDA'),
    (1, 3, 'Machine Learning Foundations',
        'Understand supervised and unsupervised ML algorithms');

-- Tasks for Phase 1 (DS Road - Python Basics)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (1, 'Python Data Types & Control Flow',    'Study lists, dicts, loops, and conditionals'),
    (1, 'Functions & OOP Basics',              'Learn to write functions and simple classes'),
    (1, 'Descriptive Statistics',              'Mean, median, mode, variance, standard deviation');

-- Tasks for Phase 2 (DS Road - Wrangling)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (2, 'Pandas DataFrames',                   'Load CSVs, filter rows, handle missing values'),
    (2, 'NumPy Arrays & Operations',           'Vectorised operations, broadcasting'),
    (2, 'Matplotlib & Seaborn Plots',          'Line, bar, scatter, heatmap visualisations');

-- Tasks for Phase 3 (DS Road - ML)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (3, 'Linear & Logistic Regression',        'Implement regression models from scratch'),
    (3, 'Decision Trees & Random Forests',     'Train tree-based models, tune hyperparameters'),
    (3, 'Model Evaluation Metrics',            'Accuracy, precision, recall, F1, ROC-AUC');

-- ========================
-- Phases for Roadmap 2: Full Stack Web Dev
-- ========================
INSERT INTO phases (roadmap_id, phase_number, phase_name, description) VALUES
    (2, 1, 'HTML, CSS & JavaScript',
        'Build responsive static pages with modern CSS and JS'),
    (2, 2, 'React & Node.js',
        'Create dynamic SPAs with React and REST APIs with Node'),
    (2, 3, 'Databases & Deployment',
        'Integrate MySQL/MongoDB and deploy to cloud');

-- Tasks for Phase 4 (Web - HTML/CSS/JS)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (4, 'HTML5 Semantic Markup',               'Structure pages with header, nav, article, aside'),
    (4, 'Responsive CSS & Flexbox',            'Mobile-first layouts, media queries'),
    (4, 'JavaScript ES6+ Basics',              'Arrow functions, promises, async/await');

-- Tasks for Phase 5 (Web - React/Node)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (5, 'React Components & State',            'Build reusable components with hooks'),
    (5, 'REST API with Express.js',            'Create CRUD endpoints, middleware'),
    (5, 'JWT Authentication',                  'Secure APIs with JSON Web Tokens');

-- Tasks for Phase 6 (Web - DB/Deploy)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (6, 'MySQL Schema Design',                 'Normalise tables, write complex joins'),
    (6, 'Docker Containerisation',             'Write Dockerfiles, compose multi-container apps'),
    (6, 'Deploy to AWS / Railway',             'Push containers, configure env variables');

-- ========================
-- Phases for Roadmap 3: ML Engineering
-- ========================
INSERT INTO phases (roadmap_id, phase_number, phase_name, description) VALUES
    (3, 1, 'Advanced ML & Deep Learning',
        'CNNs, RNNs, Transformers and hyperparameter tuning'),
    (3, 2, 'MLOps & Model Serving',
        'Track experiments, serve models as APIs');

-- Tasks for Phase 7 (MLE - Advanced ML)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (7, 'Convolutional Neural Networks',       'Build image classifiers with PyTorch/TF'),
    (7, 'Transfer Learning',                   'Fine-tune pre-trained models (ResNet, BERT)'),
    (7, 'Hyperparameter Tuning',               'Grid search, random search, Optuna');

-- Tasks for Phase 8 (MLE - MLOps)
INSERT INTO tasks (phase_id, task_name, task_description) VALUES
    (8, 'Experiment Tracking with MLflow',     'Log metrics, params, artifacts'),
    (8, 'Model Serving with FastAPI',          'Build a production-ready prediction API'),
    (8, 'CI/CD for ML Pipelines',              'Automate training and deployment workflows');

-- ========================
-- Insert Students
-- ========================
INSERT INTO students (name, email, goal) VALUES
    ('Aarav Patel',   'aarav.patel@example.com',   'Become a Data Scientist at a top tech company'),
    ('Sneha Iyer',    'sneha.iyer@example.com',    'Land a Full Stack Developer role in 6 months'),
    ('Rohan Mehta',   'rohan.mehta@example.com',   'Build and deploy ML models in production');

-- ========================
-- Roadmap Selections
-- ========================
-- Use DATE_SUB to simulate older selection dates for the "delayed" analytics demo
INSERT INTO roadmap_selection (student_id, roadmap_id, selected_at) VALUES
    (1, 1, DATE_SUB(NOW(), INTERVAL 40 DAY)),   -- Aarav selected DS Fundamentals 40 days ago
    (2, 2, DATE_SUB(NOW(), INTERVAL 35 DAY)),   -- Sneha selected Full Stack 35 days ago
    (3, 3, DATE_SUB(NOW(), INTERVAL 10 DAY));   -- Rohan selected MLE Engineering recently

-- ========================
-- Progress Records
-- ========================
-- Aarav (student 1, roadmap 1 tasks: task_id 1-9)
INSERT INTO progress (student_id, task_id, status) VALUES
    (1, 1, 'completed'),
    (1, 2, 'completed'),
    (1, 3, 'completed'),
    (1, 4, 'completed'),
    (1, 5, 'in_progress'),
    (1, 6, 'pending');
-- Aarav completed 4/9 tasks (~44%) — qualifies as "delayed" student

-- Sneha (student 2, roadmap 2 tasks: task_id 10-18)
INSERT INTO progress (student_id, task_id, status) VALUES
    (2, 10, 'completed'),
    (2, 11, 'completed'),
    (2, 12, 'completed'),
    (2, 13, 'completed'),
    (2, 14, 'completed'),
    (2, 15, 'in_progress');
-- Sneha completed 5/9 tasks (~55%) — on track

-- Rohan (student 3, roadmap 3 tasks: task_id 19-24)
-- Rohan has NO progress records — recently started, qualifies as "not started"
