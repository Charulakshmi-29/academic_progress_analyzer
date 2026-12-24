import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import db

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', os.urandom(24).hex())

# ─────────────────────────────────────────────────────────────────────────────
# INDEX / HOME DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    # Fetch basic platform stats
    query_students = "SELECT COUNT(*) FROM students"
    query_mentors = "SELECT COUNT(*) FROM mentors"
    query_roadmaps = "SELECT COUNT(*) FROM roadmaps"
    query_tasks = "SELECT COUNT(*) FROM tasks"

    try:
        s_count = db.execute_query(query_students, fetch=True)[0][0]
        m_count = db.execute_query(query_mentors, fetch=True)[0][0]
        r_count = db.execute_query(query_roadmaps, fetch=True)[0][0]
        t_count = db.execute_query(query_tasks, fetch=True)[0][0]
    except Exception as e:
        s_count = m_count = r_count = t_count = "ERR"

    stats = {
        'students': s_count,
        'mentors': m_count,
        'roadmaps': r_count,
        'tasks': t_count
    }
    return render_template('index.html', stats=stats)


# ─────────────────────────────────────────────────────────────────────────────
# STUDENT PORTAL
# ─────────────────────────────────────────────────────────────────────────────
@app.route('/student', methods=['GET', 'POST'])
def student_portal():
    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'register':
            name = request.form.get('name')
            email = request.form.get('email')
            goal = request.form.get('goal')
            query = "INSERT INTO students (name, email, goal) VALUES (%s, %s, %s)"
            res = db.execute_query(query, (name, email, goal))
            if res and res != -1:
                flash(f"Success! Your new Student ID is {res}. Please log in.", "success")
            else:
                flash("Registration failed. Email might already exist.", "error")
            return redirect(url_for('student_portal'))

        elif action == 'login':
            s_id = request.form.get('student_id')
            query = "SELECT student_id, name FROM students WHERE student_id = %s"
            user = db.execute_query(query, (s_id,), fetch=True)
            if user:
                session['student_id'] = user[0][0]
                session['student_name'] = user[0][1]
                flash(f"Welcome back, {session['student_name']}!", "success")
            else:
                flash("Invalid Student ID.", "error")
            return redirect(url_for('student_portal'))

        elif action == 'enroll':
            r_id = request.form.get('roadmap_id')
            s_id = session.get('student_id')
            if not s_id:
                flash("Please log in first.", "error")
                return redirect(url_for('student_portal'))
            
            # Check existing
            check = db.execute_query("SELECT 1 FROM roadmap_selection WHERE student_id=%s AND roadmap_id=%s", (s_id, r_id), fetch=True)
            if check:
                flash("You are already enrolled in this roadmap.", "error")
            else:
                db.execute_query("INSERT INTO roadmap_selection (student_id, roadmap_id) VALUES (%s, %s)", (s_id, r_id))
                db.execute_query("""
                    INSERT IGNORE INTO progress (student_id, task_id, status)
                    SELECT %s, t.task_id, 'pending' FROM tasks t JOIN phases p ON t.phase_id = p.phase_id WHERE p.roadmap_id = %s
                """, (s_id, r_id))
                flash("Successfully enrolled!", "success")
            return redirect(url_for('student_portal'))
        
        elif action == 'update_task':
            t_id = request.form.get('task_id')
            status = request.form.get('status')
            s_id = session.get('student_id')
            db.execute_query("""
                INSERT INTO progress (student_id, task_id, status) VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE status = VALUES(status), updated_at = CURRENT_TIMESTAMP
            """, (s_id, t_id, status))
            flash("Task status updated.", "success")
            return redirect(url_for('student_portal'))

    # GET Request Handling
    if 'student_id' not in session:
        return render_template('student_dashboard.html', student=None)

    s_id = session['student_id']
    student = {'id': s_id, 'name': session['student_name']}

    # Available Roadmaps
    q_available = """
        SELECT r.roadmap_id, r.title, r.goal, r.duration_weeks, m.name
        FROM roadmaps r LEFT JOIN mentors m ON r.mentor_id = m.mentor_id
    """
    avail_rows = db.execute_query(q_available, fetch=True)
    available = [{'id': r[0], 'title': r[1], 'goal': r[2], 'weeks': r[3], 'mentor': r[4]} for r in avail_rows]

    # Progress Summary
    q_prog = """
        SELECT r.title, COUNT(t.task_id), SUM(pr.status='completed'), SUM(pr.status='in_progress'), SUM(pr.status='pending'),
               ROUND(SUM(pr.status='completed')*100.0/NULLIF(COUNT(t.task_id),0), 1)
        FROM roadmap_selection rs JOIN roadmaps r ON rs.roadmap_id=r.roadmap_id
        JOIN phases p ON p.roadmap_id=r.roadmap_id JOIN tasks t ON t.phase_id=p.phase_id
        LEFT JOIN progress pr ON pr.student_id=%s AND pr.task_id=t.task_id
        WHERE rs.student_id=%s GROUP BY r.roadmap_id, r.title
    """
    prog_rows = db.execute_query(q_prog, (s_id, s_id), fetch=True)
    summary = [{'roadmap': p[0], 'total': p[1], 'completed': p[2] or 0, 'in_progress': p[3] or 0, 'pending': p[4] or 0, 'pct': p[5] or 0.0} for p in prog_rows]

    # Active Tasks
    q_tasks = """
        SELECT p.phase_number, p.phase_name, t.task_id, t.task_name, COALESCE(pr.status, 'pending')
        FROM roadmap_selection rs JOIN phases p ON p.roadmap_id=rs.roadmap_id
        JOIN tasks t ON t.phase_id=p.phase_id LEFT JOIN progress pr ON pr.student_id=%s AND pr.task_id=t.task_id
        WHERE rs.student_id=%s ORDER BY p.phase_number, t.task_id
    """
    task_rows = db.execute_query(q_tasks, (s_id, s_id), fetch=True)
    tasks = [{'phase_num': t[0], 'phase_name': t[1], 'task_id': t[2], 'task_name': t[3], 'status': t[4]} for t in task_rows]

    return render_template('student_dashboard.html', student=student, available_roadmaps=available, progress_summary=summary, tasks=tasks)


# ─────────────────────────────────────────────────────────────────────────────
# MENTOR PORTAL
# ─────────────────────────────────────────────────────────────────────────────
@app.route('/mentor', methods=['GET', 'POST'])
def mentor_portal():
    if request.args.get('logout'):
        session.pop('mentor_id', None)
        session.pop('mentor_name', None)
        return redirect(url_for('mentor_portal'))

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'register':
            name = request.form.get('name')
            domain = request.form.get('domain')
            exp = request.form.get('experience') or 0
            res = db.execute_query("INSERT INTO mentors (name, domain, experience_years) VALUES (%s, %s, %s)", (name, domain, exp))
            if res and res != -1:
                flash(f"Success! Your new Mentor ID is {res}. Please log in.", "success")
            else:
                flash("Registration failed.", "error")
            return redirect(url_for('mentor_portal'))

        elif action == 'login':
            m_id = request.form.get('mentor_id')
            user = db.execute_query("SELECT mentor_id, name FROM mentors WHERE mentor_id = %s", (m_id,), fetch=True)
            if user:
                session['mentor_id'] = user[0][0]
                session['mentor_name'] = user[0][1]
                flash(f"Welcome to your dashboard, {session['mentor_name']}!", "success")
            else:
                flash("Invalid Mentor ID.", "error")
            return redirect(url_for('mentor_portal'))

        elif action == 'add_roadmap':
            db.execute_query("INSERT INTO roadmaps (title, goal, duration_weeks, mentor_id) VALUES (%s, %s, %s, %s)",
                             (request.form.get('title'), request.form.get('goal'), request.form.get('weeks'), session['mentor_id']))
            flash("Roadmap created!", "success")
            return redirect(url_for('mentor_portal'))

        elif action == 'add_phase':
            db.execute_query("INSERT INTO phases (roadmap_id, phase_number, phase_name) VALUES (%s, %s, %s)",
                             (request.form.get('roadmap_id'), request.form.get('phase_number'), request.form.get('phase_name')))
            flash("Phase added to roadmap!", "success")
            return redirect(url_for('mentor_portal'))

        elif action == 'add_task':
            db.execute_query("INSERT INTO tasks (phase_id, task_name) VALUES (%s, %s)",
                             (request.form.get('phase_id'), request.form.get('task_name')))
            flash("Task added to phase!", "success")
            return redirect(url_for('mentor_portal'))

    # GET Request Handling
    if 'mentor_id' not in session:
        return render_template('mentor_dashboard.html', mentor=None)

    m_id = session['mentor_id']
    mentor = {'id': m_id, 'name': session['mentor_name']}

    q_roads = """
        SELECT r.roadmap_id, r.title, r.goal, r.duration_weeks, COUNT(rs.student_id)
        FROM roadmaps r LEFT JOIN roadmap_selection rs ON rs.roadmap_id=r.roadmap_id
        WHERE r.mentor_id=%s GROUP BY r.roadmap_id, r.title, r.goal, r.duration_weeks
    """
    roads = [{'id': r[0], 'title': r[1], 'goal': r[2], 'weeks': r[3], 'enrolled': r[4]} for r in db.execute_query(q_roads, (m_id,), fetch=True)]

    q_students = """
        SELECT s.name, s.email, r.title, ROUND(SUM(pr.status='completed')*100.0/NULLIF(COUNT(t.task_id),0), 1)
        FROM roadmaps r JOIN roadmap_selection rs ON rs.roadmap_id=r.roadmap_id JOIN students s ON s.student_id=rs.student_id
        JOIN phases p ON p.roadmap_id=r.roadmap_id JOIN tasks t ON t.phase_id=p.phase_id
        LEFT JOIN progress pr ON pr.student_id=s.student_id AND pr.task_id=t.task_id
        WHERE r.mentor_id=%s GROUP BY s.student_id, r.roadmap_id ORDER BY s.name
    """
    students = [{'name': s[0], 'email': s[1], 'roadmap': s[2], 'pct': s[3] or 0.0} for s in db.execute_query(q_students, (m_id,), fetch=True)]

    return render_template('mentor_dashboard.html', mentor=mentor, my_roadmaps=roads, enrolled_students=students)


# ─────────────────────────────────────────────────────────────────────────────
# ANALYTICS DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
@app.route('/analytics')
def analytics_portal():
    
    # 1. Avg Completion Chart
    q_avg = """
        SELECT roadmap_title, ROUND(AVG(pct_complete), 1)
        FROM (SELECT r.title AS roadmap_title,
              ROUND(SUM(pr.status = 'completed') * 100.0 / NULLIF(COUNT(t.task_id), 0), 1) AS pct_complete
              FROM roadmap_selection rs JOIN roadmaps r ON r.roadmap_id=rs.roadmap_id
              JOIN phases p ON p.roadmap_id=r.roadmap_id JOIN tasks t ON t.phase_id=p.phase_id
              LEFT JOIN progress pr ON pr.student_id = rs.student_id AND pr.task_id = t.task_id
              GROUP BY r.roadmap_id, r.title, rs.student_id) AS per_student GROUP BY roadmap_title
    """
    avg = [{'title': r[0], 'avg_pct': r[1] or 0.0} for r in db.execute_query(q_avg, fetch=True)]

    # 2. Most Popular Roadmaps
    q_pop = "SELECT r.title, COUNT(rs.student_id) FROM roadmaps r LEFT JOIN roadmap_selection rs ON rs.roadmap_id=r.roadmap_id GROUP BY r.roadmap_id ORDER BY COUNT(rs.student_id) DESC"
    pop = [{'title': r[0], 'enrolments': r[1]} for r in db.execute_query(q_pop, fetch=True)]

    # 3. Students Not Started
    q_not = """
        SELECT s.student_id, s.name, s.email, s.goal, r.title, DATE(rs.selected_at)
        FROM students s JOIN roadmap_selection rs ON rs.student_id=s.student_id JOIN roadmaps r ON r.roadmap_id=rs.roadmap_id
        WHERE NOT EXISTS (SELECT 1 FROM progress pr WHERE pr.student_id=s.student_id AND pr.status='completed')
    """
    not_start = [{'id': r[0], 'name': r[1], 'email': r[2], 'goal': r[3], 'roadmap': r[4], 'enrolled_since': r[5]} for r in db.execute_query(q_not, fetch=True)]

    # 4. Delayed Students 
    # Use 30 days logic (or less if demo data demands it, but standard requirement is > 30 days)
    q_del = """
        SELECT s.student_id, s.name, r.title, DATEDIFF(CURDATE(), DATE(rs.selected_at)), COUNT(DISTINCT t.task_id), SUM(pr.status='completed'),
               ROUND(SUM(pr.status='completed')*100.0/NULLIF(COUNT(t.task_id),0), 1) AS pct
        FROM students s JOIN roadmap_selection rs ON rs.student_id=s.student_id JOIN roadmaps r ON r.roadmap_id=rs.roadmap_id
        JOIN phases p ON p.roadmap_id=r.roadmap_id JOIN tasks t ON t.phase_id=p.phase_id
        LEFT JOIN progress pr ON pr.student_id=s.student_id AND pr.task_id=t.task_id
        WHERE DATEDIFF(CURDATE(), DATE(rs.selected_at)) > 30 
        GROUP BY s.student_id, r.title, rs.selected_at HAVING pct < 50 OR pct IS NULL
    """
    delayed = [{'id': r[0], 'name': r[1], 'roadmap': r[2], 'days': r[3], 'tasks': r[4], 'completed': r[5] or 0, 'pct': r[6] or 0.0} for r in db.execute_query(q_del, fetch=True)]

    return render_template('analytics.html', avg_completion=avg, popular_roadmaps=pop, not_started=not_start, delayed_students=delayed)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
