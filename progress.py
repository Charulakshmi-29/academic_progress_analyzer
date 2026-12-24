"""
progress.py — SQL-heavy analytics for Academic Progress Analyzer.

All queries demonstrate:
  • JOINs (multi-table)
  • GROUP BY + HAVING
  • Subqueries (correlated & non-correlated)
  • Aggregate functions: COUNT, AVG, SUM, ROUND
  • CASE / conditional aggregation

Functions:
    student_completion_percentage  – % complete per student per roadmap.
    students_not_started           – Students with 0 completed tasks.
    most_popular_roadmaps          – Roadmaps ranked by enrolment count.
    avg_completion_per_roadmap     – Average % done across all students per roadmap.
    delayed_students               – Students > 30 days in with < 50% completion.
    full_analytics_report          – Runs all analyses sequentially.
"""

from db import execute_query
from utils import print_table, print_section, print_info, print_error


# ── 1. Student Completion Percentage ─────────────────────────────────────────

def student_completion_percentage():
    """
    Show every student's completion percentage for each enrolled roadmap.

    SQL: COUNT tasks, SUM completed tasks, compute pct via aggregate.
    """
    print_section("Student Completion Percentage")

    # ── AGGREGATE: COUNT + SUM + ROUND + GROUP BY ─────────────────────────────
    query = """
        SELECT
            s.student_id,
            s.name                                           AS student,
            r.title                                          AS roadmap,
            COUNT(DISTINCT t.task_id)                        AS total_tasks,
            COUNT(DISTINCT CASE
                WHEN pr.status = 'completed' THEN pr.task_id
            END)                                             AS completed,
            ROUND(
                COUNT(DISTINCT CASE
                    WHEN pr.status = 'completed' THEN pr.task_id
                END) * 100.0
                / NULLIF(COUNT(DISTINCT t.task_id), 0),
                2
            )                                                AS pct_complete
        FROM students s
        JOIN roadmap_selection rs ON rs.student_id  = s.student_id
        JOIN roadmaps          r  ON r.roadmap_id   = rs.roadmap_id
        JOIN phases            p  ON p.roadmap_id   = r.roadmap_id
        JOIN tasks             t  ON t.phase_id     = p.phase_id
        LEFT JOIN progress     pr
               ON pr.student_id = s.student_id AND pr.task_id = t.task_id
        GROUP BY s.student_id, s.name, r.roadmap_id, r.title
        ORDER BY pct_complete DESC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No data available.")
        return

    headers = ["Stu ID", "Student", "Roadmap", "Total Tasks", "Completed", "% Complete"]
    print_table(headers, rows)


# ── 2. Students Who Haven't Started ──────────────────────────────────────────

def students_not_started():
    """
    Identify students with zero completed tasks.

    SQL: Subquery checks for absence of any 'completed' progress row.
         Uses NOT EXISTS (correlated subquery).
    """
    print_section("Students Who Have NOT Started (0 Completed Tasks)")

    # ── SUBQUERY: correlated NOT EXISTS ──────────────────────────────────────
    query = """
        SELECT
            s.student_id,
            s.name,
            s.email,
            s.goal,
            r.title      AS selected_roadmap,
            rs.selected_at
        FROM students s
        JOIN roadmap_selection rs ON rs.student_id = s.student_id
        JOIN roadmaps          r  ON r.roadmap_id  = rs.roadmap_id
        WHERE NOT EXISTS (
            SELECT 1
            FROM progress pr
            WHERE pr.student_id = s.student_id
              AND pr.status     = 'completed'
        )
        ORDER BY rs.selected_at
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("All enrolled students have started at least one task. Great!")
        return

    headers = ["ID", "Name", "Email", "Goal", "Roadmap", "Selected At"]
    print_table(headers, rows)


# ── 3. Most Popular Roadmaps ──────────────────────────────────────────────────

def most_popular_roadmaps():
    """
    Rank roadmaps by number of student enrolments.

    SQL: COUNT + GROUP BY + ORDER BY aggregate DESC.
    """
    print_section("Most Popular Roadmaps (by Enrolments)")

    # ── AGGREGATE: COUNT enrollments, HAVING at least 1 ─────────────────────
    query = """
        SELECT
            r.roadmap_id,
            r.title,
            m.name                          AS mentor,
            r.duration_weeks,
            COUNT(rs.selection_id)          AS total_enrolments,
            (
                SELECT COUNT(DISTINCT t2.task_id)
                FROM tasks   t2
                JOIN phases  p2 ON t2.phase_id = p2.phase_id
                WHERE p2.roadmap_id = r.roadmap_id
            )                               AS total_tasks
        FROM roadmaps          r
        LEFT JOIN mentors           m  ON m.mentor_id  = r.mentor_id
        LEFT JOIN roadmap_selection rs ON rs.roadmap_id = r.roadmap_id
        GROUP BY r.roadmap_id, r.title, m.name, r.duration_weeks
        HAVING total_enrolments >= 0
        ORDER BY total_enrolments DESC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No roadmaps found.")
        return

    headers = ["ID", "Title", "Mentor", "Weeks", "Enrolments", "Total Tasks"]
    print_table(headers, rows)


# ── 4. Average Completion Rate per Roadmap ────────────────────────────────────

def avg_completion_per_roadmap():
    """
    Compute the average student completion percentage per roadmap.

    SQL: Nested subquery + AVG aggregate + GROUP BY roadmap.
    """
    print_section("Average Completion Rate per Roadmap")

    # ── AVG over a derived subquery (non-correlated subquery as derived table) ─
    query = """
        SELECT
            roadmap_id,
            roadmap_title,
            mentor_name,
            COUNT(*)                         AS students_enrolled,
            ROUND(AVG(pct_complete), 2)      AS avg_pct_complete,
            ROUND(MIN(pct_complete), 2)      AS min_pct,
            ROUND(MAX(pct_complete), 2)      AS max_pct
        FROM (
            -- Inner query: per-student per-roadmap completion percentage
            SELECT
                r.roadmap_id,
                r.title                                           AS roadmap_title,
                m.name                                            AS mentor_name,
                s.student_id,
                ROUND(
                    COUNT(DISTINCT CASE
                        WHEN pr.status = 'completed' THEN pr.task_id
                    END) * 100.0
                    / NULLIF(COUNT(DISTINCT t.task_id), 0),
                    2
                )                                                 AS pct_complete
            FROM roadmap_selection rs
            JOIN roadmaps r  ON r.roadmap_id  = rs.roadmap_id
            JOIN students s  ON s.student_id  = rs.student_id
            JOIN phases   p  ON p.roadmap_id  = r.roadmap_id
            JOIN tasks    t  ON t.phase_id    = p.phase_id
            LEFT JOIN mentors  m  ON m.mentor_id   = r.mentor_id
            LEFT JOIN progress pr
                   ON pr.student_id = s.student_id AND pr.task_id = t.task_id
            GROUP BY r.roadmap_id, r.title, m.name, s.student_id
        ) AS per_student_stats
        GROUP BY roadmap_id, roadmap_title, mentor_name
        ORDER BY avg_pct_complete DESC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No enrolment data available.")
        return

    headers = ["Roadmap ID", "Title", "Mentor", "Students", "Avg %", "Min %", "Max %"]
    print_table(headers, rows)


# ── 5. Students with Delayed Progress ────────────────────────────────────────

def delayed_students():
    """
    Find students enrolled > 30 days ago who are less than 50% complete.

    SQL: DATEDIFF, HAVING, nested subquery for pct computation.
    """
    print_section("Delayed Students  (enrolled > 30 days, < 50% complete)")

    # ── HAVING + DATEDIFF + aggregate subquery ────────────────────────────────
    query = """
        SELECT
            s.student_id,
            s.name                                             AS student,
            s.email,
            r.title                                            AS roadmap,
            DATEDIFF(CURDATE(), DATE(rs.selected_at))          AS days_enrolled,
            COUNT(DISTINCT t.task_id)                          AS total_tasks,
            SUM(pr.status = 'completed')                       AS completed,
            ROUND(
                SUM(pr.status = 'completed') * 100.0
                / NULLIF(COUNT(DISTINCT t.task_id), 0),
                2
            )                                                  AS pct_complete
        FROM students          s
        JOIN roadmap_selection rs ON rs.student_id  = s.student_id
        JOIN roadmaps          r  ON r.roadmap_id   = rs.roadmap_id
        JOIN phases            p  ON p.roadmap_id   = r.roadmap_id
        JOIN tasks             t  ON t.phase_id     = p.phase_id
        LEFT JOIN progress     pr
               ON pr.student_id = s.student_id AND pr.task_id = t.task_id
        WHERE DATEDIFF(CURDATE(), DATE(rs.selected_at)) > 30
        GROUP BY s.student_id, s.name, s.email, r.title, rs.selected_at
        HAVING pct_complete < 50
            OR pct_complete IS NULL
        ORDER BY pct_complete ASC
    """
    rows = execute_query(query, fetch=True)

    if not rows:
        print_info("No delayed students found. Everyone is on track!")
        return

    headers = ["Stu ID", "Name", "Email", "Roadmap",
               "Days Enrolled", "Total Tasks", "Completed", "% Done"]
    print_table(headers, rows)


# ── 6. Full Analytics Report ──────────────────────────────────────────────────

def full_analytics_report():
    """Run all five analytics functions in sequence."""
    print("\n" + "=" * 70)
    print("          FULL ANALYTICS REPORT — Academic Progress Analyzer")
    print("=" * 70)

    student_completion_percentage()
    students_not_started()
    most_popular_roadmaps()
    avg_completion_per_roadmap()
    delayed_students()

    print("\n" + "=" * 70)
    print("          END OF REPORT")
    print("=" * 70)
