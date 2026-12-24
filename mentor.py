"""
mentor.py — Mentor-facing operations for Academic Progress Analyzer.

Functions:
    register_mentor            – Insert a new mentor record.
    add_roadmap                – Create a roadmap linked to a mentor.
    add_phase                  – Add a phase to an existing roadmap.
    add_task                   – Add a task to an existing phase.
    view_my_roadmaps           – List all roadmaps created by a mentor (JOIN).
    view_enrolled_students     – List students enrolled on mentor's roadmaps.
"""

from db import execute_query
from utils import print_table, print_section, print_success, print_error, print_info


# ── 1. Register Mentor ────────────────────────────────────────────────────────

def register_mentor():
    """Prompt for mentor details and INSERT into mentors table."""
    print_section("Register New Mentor")

    name  = input("  Full Name          : ").strip()
    domain = input("  Domain / Expertise : ").strip()
    try:
        experience = int(input("  Years of Experience: ").strip())
    except ValueError:
        experience = 0

    if not name:
        print_error("Name is required.")
        return

    # ── DML: INSERT with parameterised query ──────────────────────────────────
    query = """
        INSERT INTO mentors (name, domain, experience_years)
        VALUES (%s, %s, %s)
    """
    new_id = execute_query(query, (name, domain, experience))

    if new_id and new_id != -1:
        print_success(f"Mentor registered! Your Mentor ID is: {new_id}")
    else:
        print_error("Registration failed. Please try again.")


# ── 2. Add Roadmap ────────────────────────────────────────────────────────────

def add_roadmap():
    """Create a new roadmap and link it to a mentor (INSERT into roadmaps)."""
    print_section("Add New Roadmap")

    try:
        mentor_id = int(input("  Your Mentor ID  : "))
    except ValueError:
        print_error("Invalid Mentor ID.")
        return

    title    = input("  Roadmap Title   : ").strip()
    goal     = input("  Roadmap Goal    : ").strip()
    try:
        weeks = int(input("  Duration (weeks): "))
    except ValueError:
        weeks = 4

    if not title:
        print_error("Title is required.")
        return

    # ── DML: INSERT into roadmaps ─────────────────────────────────────────────
    query = """
        INSERT INTO roadmaps (title, goal, duration_weeks, mentor_id)
        VALUES (%s, %s, %s, %s)
    """
    new_id = execute_query(query, (title, goal, weeks, mentor_id))

    if new_id and new_id != -1:
        print_success(f"Roadmap created! Roadmap ID: {new_id}")
    else:
        print_error("Failed to create roadmap. Verify your Mentor ID.")


# ── 3. Add Phase ──────────────────────────────────────────────────────────────

def add_phase():
    """Append a new phase to an existing roadmap (INSERT into phases)."""
    print_section("Add Phase to Roadmap")

    try:
        roadmap_id    = int(input("  Roadmap ID    : "))
        phase_number  = int(input("  Phase Number  : "))
    except ValueError:
        print_error("Invalid input.")
        return

    phase_name  = input("  Phase Name    : ").strip()
    description = input("  Description   : ").strip()

    if not phase_name:
        print_error("Phase name is required.")
        return

    # ── DML: INSERT into phases ───────────────────────────────────────────────
    query = """
        INSERT INTO phases (roadmap_id, phase_number, phase_name, description)
        VALUES (%s, %s, %s, %s)
    """
    new_id = execute_query(query, (roadmap_id, phase_number, phase_name, description))

    if new_id and new_id != -1:
        print_success(f"Phase added! Phase ID: {new_id}")
    else:
        print_error("Failed to add phase. Verify Roadmap ID.")


# ── 4. Add Task ───────────────────────────────────────────────────────────────

def add_task():
    """Insert a new task into a phase (INSERT into tasks)."""
    print_section("Add Task to Phase")

    try:
        phase_id = int(input("  Phase ID          : "))
    except ValueError:
        print_error("Invalid Phase ID.")
        return

    task_name   = input("  Task Name         : ").strip()
    task_desc   = input("  Task Description  : ").strip()

    if not task_name:
        print_error("Task name is required.")
        return

    # ── DML: INSERT into tasks ────────────────────────────────────────────────
    query = """
        INSERT INTO tasks (phase_id, task_name, task_description)
        VALUES (%s, %s, %s)
    """
    new_id = execute_query(query, (phase_id, task_name, task_desc))

    if new_id and new_id != -1:
        print_success(f"Task added! Task ID: {new_id}")
    else:
        print_error("Failed to add task. Verify Phase ID.")


# ── 5. View My Roadmaps ───────────────────────────────────────────────────────

def view_my_roadmaps():
    """List all roadmaps created by a mentor with phase/task counts."""
    print_section("My Roadmaps")

    try:
        mentor_id = int(input("  Your Mentor ID: "))
    except ValueError:
        print_error("Invalid Mentor ID.")
        return

    # ── JOIN: roadmaps → phases → tasks + aggregate counts ───────────────────
    query = """
        SELECT
            r.roadmap_id,
            r.title,
            r.goal,
            r.duration_weeks,
            COUNT(DISTINCT p.phase_id)         AS total_phases,
            COUNT(DISTINCT t.task_id)          AS total_tasks,
            COUNT(DISTINCT rs.student_id)      AS enrolled_students
        FROM roadmaps r
        LEFT JOIN phases           p  ON p.roadmap_id  = r.roadmap_id
        LEFT JOIN tasks            t  ON t.phase_id    = p.phase_id
        LEFT JOIN roadmap_selection rs ON rs.roadmap_id = r.roadmap_id
        WHERE r.mentor_id = %s
        GROUP BY r.roadmap_id, r.title, r.goal, r.duration_weeks
        ORDER BY enrolled_students DESC
    """
    rows = execute_query(query, (mentor_id,), fetch=True)

    if not rows:
        print_info("No roadmaps found for this mentor ID.")
        return

    headers = ["ID", "Title", "Goal", "Weeks", "Phases", "Tasks", "Enrolled"]
    print_table(headers, rows)


# ── 6. View Enrolled Students ─────────────────────────────────────────────────

def view_enrolled_students():
    """Show all students enrolled in the mentor's roadmaps with progress stats."""
    print_section("Students Enrolled in My Roadmaps")

    try:
        mentor_id = int(input("  Your Mentor ID: "))
    except ValueError:
        print_error("Invalid Mentor ID.")
        return

    # ── JOIN: mentors → roadmaps → roadmap_selection → students → progress ────
    query = """
        SELECT
            s.student_id,
            s.name                                           AS student_name,
            s.email,
            r.title                                          AS roadmap,
            rs.selected_at,
            COUNT(t.task_id)                                 AS total_tasks,
            SUM(pr.status = 'completed')                     AS completed_tasks,
            ROUND(
                SUM(pr.status = 'completed') * 100.0
                / NULLIF(COUNT(t.task_id), 0),
                1
            )                                                AS pct_done
        FROM roadmaps r
        JOIN roadmap_selection rs ON rs.roadmap_id  = r.roadmap_id
        JOIN students          s  ON s.student_id   = rs.student_id
        JOIN phases            p  ON p.roadmap_id   = r.roadmap_id
        JOIN tasks             t  ON t.phase_id     = p.phase_id
        LEFT JOIN progress     pr
               ON pr.student_id = s.student_id AND pr.task_id = t.task_id
        WHERE r.mentor_id = %s
        GROUP BY s.student_id, s.name, s.email, r.title, rs.selected_at
        ORDER BY pct_done DESC
    """
    rows = execute_query(query, (mentor_id,), fetch=True)

    if not rows:
        print_info("No students enrolled in your roadmaps yet.")
        return

    headers = ["StuID", "Name", "Email", "Roadmap", "Selected At",
               "Total Tasks", "Completed", "% Done"]
    print_table(headers, rows)
