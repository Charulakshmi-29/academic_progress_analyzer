"""
roadmap.py — Roadmap, phase, and task browsing functions.

Functions:
    list_all_roadmaps    – Display every roadmap with mentor details (JOIN).
    view_roadmap_detail  – Show phases and tasks for one roadmap (multi-JOIN).
    list_all_mentors     – Show all registered mentors.
"""

from db import execute_query
from utils import print_table, print_section, print_info, print_error


# ── 1. List All Roadmaps ──────────────────────────────────────────────────────

def list_all_roadmaps():
    """Display every roadmap with its mentor, phase count, and task count."""
    print_section("All Roadmaps")

    # ── JOIN: roadmaps ← mentors, COUNT phases & tasks via subqueries ─────────
    query = """
        SELECT
            r.roadmap_id,
            r.title,
            r.goal,
            r.duration_weeks                           AS weeks,
            m.name                                     AS mentor,
            m.domain,
            (
                SELECT COUNT(*)
                FROM phases p
                WHERE p.roadmap_id = r.roadmap_id
            )                                          AS phases,
            (
                SELECT COUNT(*)
                FROM tasks t
                JOIN phases p ON t.phase_id = p.phase_id
                WHERE p.roadmap_id = r.roadmap_id
            )                                          AS tasks
        FROM roadmaps r
        LEFT JOIN mentors m ON m.mentor_id = r.mentor_id
        ORDER BY r.roadmap_id
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No roadmaps in the database yet.")
        return

    headers = ["ID", "Title", "Goal", "Weeks", "Mentor", "Domain", "Phases", "Tasks"]
    print_table(headers, rows)


# ── 2. View Roadmap Detail ────────────────────────────────────────────────────

def view_roadmap_detail():
    """Show all phases and tasks for a specific roadmap (multi-table JOIN)."""
    print_section("Roadmap Detail")

    try:
        roadmap_id = int(input("  Roadmap ID: "))
    except ValueError:
        print_error("Invalid Roadmap ID.")
        return

    # ── Roadmap header ────────────────────────────────────────────────────────
    header_query = """
        SELECT r.title, r.goal, r.duration_weeks, m.name, m.domain
        FROM roadmaps r
        LEFT JOIN mentors m ON m.mentor_id = r.mentor_id
        WHERE r.roadmap_id = %s
    """
    header = execute_query(header_query, (roadmap_id,), fetch=True)
    if not header:
        print_info("Roadmap not found.")
        return

    title, goal, weeks, mentor, domain = header[0]
    print(f"\n  Title   : {title}")
    print(f"  Goal    : {goal}")
    print(f"  Duration: {weeks} weeks")
    print(f"  Mentor  : {mentor} ({domain})")

    # ── JOIN: phases → tasks ──────────────────────────────────────────────────
    detail_query = """
        SELECT
            p.phase_number,
            p.phase_name,
            p.description           AS phase_description,
            t.task_id,
            t.task_name,
            t.task_description
        FROM phases p
        JOIN tasks  t ON t.phase_id = p.phase_id
        WHERE p.roadmap_id = %s
        ORDER BY p.phase_number, t.task_id
    """
    rows = execute_query(detail_query, (roadmap_id,), fetch=True)

    if not rows:
        print_info("No phases/tasks added to this roadmap yet.")
        return

    headers = ["Phase#", "Phase Name", "Phase Info", "Task ID", "Task Name", "Task Info"]
    print_table(headers, rows, col_width=30)


# ── 3. List All Mentors ───────────────────────────────────────────────────────

def list_all_mentors():
    """Show all mentors with the count of roadmaps they have created."""
    print_section("All Mentors")

    # ── LEFT JOIN + GROUP BY + COUNT ─────────────────────────────────────────
    query = """
        SELECT
            m.mentor_id,
            m.name,
            m.domain,
            m.experience_years                   AS exp_years,
            COUNT(r.roadmap_id)                  AS roadmaps_created
        FROM mentors m
        LEFT JOIN roadmaps r ON r.mentor_id = m.mentor_id
        GROUP BY m.mentor_id, m.name, m.domain, m.experience_years
        ORDER BY roadmaps_created DESC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No mentors registered yet.")
        return

    headers = ["ID", "Name", "Domain", "Exp (Yrs)", "Roadmaps Created"]
    print_table(headers, rows)
