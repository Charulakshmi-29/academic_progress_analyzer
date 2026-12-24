"""
student.py — All student-facing operations for Academic Progress Analyzer.

Functions:
    register_student         – Insert a new student record.
    view_available_roadmaps  – List roadmaps with mentor info (JOIN).
    select_roadmap           – Enrol a student onto a roadmap.
    view_my_tasks            – List tasks for the student's roadmap (multi-JOIN).
    update_task_status       – Update (or insert) a progress record.
    view_my_progress_summary – Aggregated completion stats (COUNT, GROUP BY).
"""

from db import execute_query
from utils import print_table, print_section, print_success, print_error, print_info


# ── 1. Register Student ───────────────────────────────────────────────────────

def register_student():
    """Prompt for student details and INSERT into students table."""
    print_section("Register New Student")

    name  = input("  Full Name  : ").strip()
    email = input("  Email      : ").strip()
    goal  = input("  Career Goal: ").strip()

    if not name or not email:
        print_error("Name and email are required.")
        return

    # ── DML: INSERT with parameterised query ──────────────────────────────────
    query = """
        INSERT INTO students (name, email, goal)
        VALUES (%s, %s, %s)
    """
    new_id = execute_query(query, (name, email, goal))

    if new_id and new_id != -1:
        print_success(f"Student registered! Your Student ID is: {new_id}")
    else:
        print_error("Registration failed. Email may already be registered.")


# ── 2. View Available Roadmaps ────────────────────────────────────────────────

def view_available_roadmaps():
    """Display all roadmaps with mentor name and domain using a JOIN."""
    print_section("Available Roadmaps")

    # ── DML / JOIN: roadmaps ← mentors ───────────────────────────────────────
    query = """
        SELECT
            r.roadmap_id,
            r.title                         AS roadmap_title,
            r.goal,
            r.duration_weeks,
            m.name                          AS mentor_name,
            m.domain                        AS mentor_domain,
            COUNT(DISTINCT rs.selection_id) AS enrolled_students
        FROM roadmaps r
        LEFT JOIN mentors           m  ON r.mentor_id   = m.mentor_id
        LEFT JOIN roadmap_selection rs ON r.roadmap_id  = rs.roadmap_id
        GROUP BY r.roadmap_id, r.title, r.goal, r.duration_weeks,
                 m.name, m.domain
        ORDER BY enrolled_students DESC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No roadmaps available yet. Ask a mentor to add one!")
        return

    headers = ["ID", "Title", "Goal", "Weeks", "Mentor", "Domain", "Enrolled"]
    print_table(headers, rows)


# ── 3. Select a Roadmap ───────────────────────────────────────────────────────

def select_roadmap():
    """Allow a student to enrol on a roadmap (INSERT into roadmap_selection)."""
    print_section("Select a Roadmap")

    try:
        student_id = int(input("  Your Student ID : "))
        roadmap_id = int(input("  Roadmap ID      : "))
    except ValueError:
        print_error("Please enter valid numeric IDs.")
        return

    # Guard: prevent duplicate selection
    check_query = """
        SELECT selection_id
        FROM roadmap_selection
        WHERE student_id = %s AND roadmap_id = %s
    """
    existing = execute_query(check_query, (student_id, roadmap_id), fetch=True)
    if existing:
        print_info("You have already selected this roadmap.")
        return

    # ── DML: INSERT into roadmap_selection ───────────────────────────────────
    query = """
        INSERT INTO roadmap_selection (student_id, roadmap_id)
        VALUES (%s, %s)
    """
    new_id = execute_query(query, (student_id, roadmap_id))

    if new_id and new_id != -1:
        print_success(f"Roadmap selected! Selection ID: {new_id}")

        # Auto-initialise progress rows as 'pending' for all tasks in this roadmap
        init_query = """
            INSERT IGNORE INTO progress (student_id, task_id, status)
            SELECT %s, t.task_id, 'pending'
            FROM tasks t
            JOIN phases p ON t.phase_id = p.phase_id
            WHERE p.roadmap_id = %s
        """
        execute_query(init_query, (student_id, roadmap_id))
        print_info("All tasks initialised with 'pending' status.")
    else:
        print_error("Selection failed. Check student/roadmap IDs.")


# ── 4. View My Tasks ──────────────────────────────────────────────────────────

def view_my_tasks():
    """Show all tasks for a student's selected roadmap via multi-table JOIN."""
    print_section("My Tasks")

    try:
        student_id = int(input("  Your Student ID : "))
    except ValueError:
        print_error("Invalid Student ID.")
        return

    # ── JOIN: students → roadmap_selection → roadmaps → phases → tasks → progress
    query = """
        SELECT
            r.title                 AS roadmap,
            p.phase_number,
            p.phase_name,
            t.task_id,
            t.task_name,
            COALESCE(pr.status, 'pending') AS status
        FROM roadmap_selection rs
        JOIN roadmaps  r  ON rs.roadmap_id = r.roadmap_id
        JOIN phases    p  ON p.roadmap_id  = r.roadmap_id
        JOIN tasks     t  ON t.phase_id    = p.phase_id
        LEFT JOIN progress pr
               ON pr.student_id = %s AND pr.task_id = t.task_id
        WHERE rs.student_id = %s
        ORDER BY p.phase_number, t.task_id
    """
    rows = execute_query(query, (student_id, student_id), fetch=True)

    if not rows:
        print_info("No tasks found. Make sure you have selected a roadmap first.")
        return

    headers = ["Roadmap", "Phase#", "Phase Name", "Task ID", "Task Name", "Status"]
    print_table(headers, rows)


# ── 5. Update Task Status ─────────────────────────────────────────────────────

def update_task_status():
    """Update a student's progress status for a specific task (UPSERT pattern)."""
    print_section("Update Task Status")

    try:
        student_id = int(input("  Your Student ID : "))
        task_id    = int(input("  Task ID         : "))
    except ValueError:
        print_error("Invalid ID.")
        return

    print("  Status options: 1) pending  2) in_progress  3) completed")
    choice = input("  Choose (1/2/3)  : ").strip()
    status_map = {"1": "pending", "2": "in_progress", "3": "completed"}
    status = status_map.get(choice)

    if not status:
        print_error("Invalid choice.")
        return

    # ── DML: INSERT … ON DUPLICATE KEY UPDATE (UPSERT) ───────────────────────
    query = """
        INSERT INTO progress (student_id, task_id, status)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
            status     = VALUES(status),
            updated_at = CURRENT_TIMESTAMP
    """
    result = execute_query(query, (student_id, task_id, status))

    if result != -1:
        print_success(f"Task {task_id} status updated to '{status}'.")
    else:
        print_error("Update failed. Check your student and task IDs.")


# ── 6. View My Progress Summary ───────────────────────────────────────────────

def view_my_progress():
    """Show aggregated completion summary using COUNT and GROUP BY."""
    print_section("My Progress Summary")

    try:
        student_id = int(input("  Your Student ID : "))
    except ValueError:
        print_error("Invalid Student ID.")
        return

    # ── SQL: Aggregate per-status counts + percentage ─────────────────────────
    query = """
        SELECT
            r.title                                        AS roadmap,
            COUNT(t.task_id)                               AS total_tasks,
            SUM(pr.status = 'completed')                   AS completed,
            SUM(pr.status = 'in_progress')                 AS in_progress,
            SUM(pr.status = 'pending')                     AS pending,
            ROUND(
                SUM(pr.status = 'completed') * 100.0
                / NULLIF(COUNT(t.task_id), 0),
                2
            )                                              AS pct_complete
        FROM roadmap_selection rs
        JOIN roadmaps r ON rs.roadmap_id  = r.roadmap_id
        JOIN phases   p ON p.roadmap_id   = r.roadmap_id
        JOIN tasks    t ON t.phase_id     = p.phase_id
        LEFT JOIN progress pr
               ON pr.student_id = %s AND pr.task_id = t.task_id
        WHERE rs.student_id = %s
        GROUP BY r.roadmap_id, r.title
    """
    rows = execute_query(query, (student_id, student_id), fetch=True)

    if not rows:
        print_info("No progress data found. Select a roadmap first.")
        return

    headers = ["Roadmap", "Total Tasks", "Completed", "In Progress", "Pending", "% Complete"]
    print_table(headers, rows)
