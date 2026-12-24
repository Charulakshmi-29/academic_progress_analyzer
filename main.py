"""
main.py — CLI menu driver for Academic Progress Analyzer.

Entry point for the application. Presents a top-level menu to choose
a role (Student / Mentor / Analytics) and delegates to the appropriate
module functions.

Run: python main.py
"""

import sys
from utils import print_section, print_error, print_info

# Module imports — each module only imports from db.py and utils.py
import student  as student_module
import mentor   as mentor_module
import roadmap  as roadmap_module
import progress as progress_module


# ── Banner ────────────────────────────────────────────────────────────────────

BANNER = r"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║        █████╗  ██████╗  █████╗ ██████╗ ███████╗███╗   ███╗      ║
║       ██╔══██╗██╔════╝ ██╔══██╗██╔══██╗██╔════╝████╗ ████║      ║
║       ███████║██║      ███████║██║  ██║█████╗  ██╔████╔██║      ║
║       ██╔══██║██║      ██╔══██║██║  ██║██╔══╝  ██║╚██╔╝██║      ║
║       ██║  ██║╚██████╗ ██║  ██║██████╔╝███████╗██║ ╚═╝ ██║      ║
║       ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝     ╚═╝      ║
║                                                                  ║
║              PROGRESS  ANALYZER  —  DBMS Project                ║
║              Python + MySQL  |  Terminal Application             ║
╚══════════════════════════════════════════════════════════════════╝
"""

# ── Menu Definitions ──────────────────────────────────────────────────────────

MAIN_MENU = """
  ┌──────────────────────────────────┐
  │         MAIN MENU                │
  ├──────────────────────────────────┤
  │  1. Student Portal               │
  │  2. Mentor Portal                │
  │  3. Browse Roadmaps              │
  │  4. Analytics & Reports          │
  │  0. Exit                         │
  └──────────────────────────────────┘
"""

STUDENT_MENU = """
  ┌──────────────────────────────────┐
  │         STUDENT PORTAL           │
  ├──────────────────────────────────┤
  │  1. Register as Student          │
  │  2. View Available Roadmaps      │
  │  3. Select a Roadmap             │
  │  4. View My Tasks                │
  │  5. Update Task Status           │
  │  6. View My Progress Summary     │
  │  0. Back to Main Menu            │
  └──────────────────────────────────┘
"""

MENTOR_MENU = """
  ┌──────────────────────────────────┐
  │          MENTOR PORTAL           │
  ├──────────────────────────────────┤
  │  1. Register as Mentor           │
  │  2. Add a Roadmap                │
  │  3. Add Phase to Roadmap         │
  │  4. Add Task to Phase            │
  │  5. View My Roadmaps             │
  │  6. View Students in My Roadmaps │
  │  0. Back to Main Menu            │
  └──────────────────────────────────┘
"""

BROWSE_MENU = """
  ┌──────────────────────────────────┐
  │         BROWSE ROADMAPS          │
  ├──────────────────────────────────┤
  │  1. List All Roadmaps            │
  │  2. View Roadmap Detail          │
  │  3. List All Mentors             │
  │  0. Back to Main Menu            │
  └──────────────────────────────────┘
"""

ANALYTICS_MENU = """
  ┌──────────────────────────────────┐
  │       ANALYTICS & REPORTS        │
  ├──────────────────────────────────┤
  │  1. Student Completion %         │
  │  2. Students Not Started         │
  │  3. Most Popular Roadmaps        │
  │  4. Avg Completion per Roadmap   │
  │  5. Delayed Students             │
  │  6. Full Analytics Report        │
  │  0. Back to Main Menu            │
  └──────────────────────────────────┘
"""


# ── Sub-menu Handlers ─────────────────────────────────────────────────────────

def student_portal():
    while True:
        print(STUDENT_MENU)
        choice = input("  Enter choice: ").strip()
        if   choice == "1": student_module.register_student()
        elif choice == "2": student_module.view_available_roadmaps()
        elif choice == "3": student_module.select_roadmap()
        elif choice == "4": student_module.view_my_tasks()
        elif choice == "5": student_module.update_task_status()
        elif choice == "6": student_module.view_my_progress()
        elif choice == "0": break
        else: print_error("Invalid choice. Enter a number from the menu.")
        input("\n  Press Enter to continue…")


def mentor_portal():
    while True:
        print(MENTOR_MENU)
        choice = input("  Enter choice: ").strip()
        if   choice == "1": mentor_module.register_mentor()
        elif choice == "2": mentor_module.add_roadmap()
        elif choice == "3": mentor_module.add_phase()
        elif choice == "4": mentor_module.add_task()
        elif choice == "5": mentor_module.view_my_roadmaps()
        elif choice == "6": mentor_module.view_enrolled_students()
        elif choice == "0": break
        else: print_error("Invalid choice.")
        input("\n  Press Enter to continue…")


def browse_roadmaps():
    while True:
        print(BROWSE_MENU)
        choice = input("  Enter choice: ").strip()
        if   choice == "1": roadmap_module.list_all_roadmaps()
        elif choice == "2": roadmap_module.view_roadmap_detail()
        elif choice == "3": roadmap_module.list_all_mentors()
        elif choice == "0": break
        else: print_error("Invalid choice.")
        input("\n  Press Enter to continue…")


def analytics_portal():
    while True:
        print(ANALYTICS_MENU)
        choice = input("  Enter choice: ").strip()
        if   choice == "1": progress_module.student_completion_percentage()
        elif choice == "2": progress_module.students_not_started()
        elif choice == "3": progress_module.most_popular_roadmaps()
        elif choice == "4": progress_module.avg_completion_per_roadmap()
        elif choice == "5": progress_module.delayed_students()
        elif choice == "6": progress_module.full_analytics_report()
        elif choice == "0": break
        else: print_error("Invalid choice.")
        input("\n  Press Enter to continue…")


# ── Main Entry Point ──────────────────────────────────────────────────────────

def main():
    print(BANNER)
    print_info("Connecting to MySQL database…")

    # Test connection on startup
    from db import get_connection
    try:
        conn = get_connection()
        conn.close()
        print("  ✔  Connected to 'academic_progress_analyzer' database.\n")
    except SystemExit:
        sys.exit(1)

    while True:
        print(MAIN_MENU)
        choice = input("  Enter choice: ").strip()

        if   choice == "1": student_portal()
        elif choice == "2": mentor_portal()
        elif choice == "3": browse_roadmaps()
        elif choice == "4": analytics_portal()
        elif choice == "0":
            print("\n  Goodbye! Keep learning, keep growing. 🚀\n")
            sys.exit(0)
        else:
            print_error("Invalid choice. Enter 0–4.")


if __name__ == "__main__":
    main()
