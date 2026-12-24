# Academic Progress Analyzer

An offline database management system (DBMS) project with a terminal app and a Flask web interface, for tracking student academic progress and mentor roadmaps. This project is built completely with Python and MySQL.

## Features

*   **Student Portal**: Register, browse mentor-created roadmaps, enroll, and track progress on individual tasks (Pending, In Progress, Completed). Check overall completion percentage.
*   **Mentor Portal**: Register, build detailed roadmaps divided into phases and actionable tasks. View enrolled students and monitor their progress.
*   **Analytics & Reports**: Rich SQL-driven analysis including:
    *   Student completion percentage for every roadmap.
    *   List of students who enrolled but haven't started.
    *   Most popular roadmaps by enrollment count.
    *   Average completion rate calculated across all students per roadmap.
    *   Identification of "delayed" students (enrolled > 30 days, < 50% complete).

## Screenshots

**Home**
![Home page](docs/screenshots/home.png)

**Student dashboard: available roadmaps and progress summary**
![Student dashboard](docs/screenshots/student-dashboard.png)

**Student tasks with status updates**
![Student tasks](docs/screenshots/student-tasks.png)

**Mentor portal: create roadmaps, phases and tasks**
![Mentor create content](docs/screenshots/mentor-create-content.png)

**Analytics: average completion and most popular roadmaps**
![Analytics](docs/screenshots/analytics.png)

## Core Concepts Demonstrated

*   **DDL & DML**: Creating normalized tables, inserting, and updating records.
*   **Foreign Keys & Constraints**: Referential integrity using `ON DELETE CASCADE`.
*   **Advanced Queries**: Complex multi-table `JOIN`s, `GROUP BY`, `HAVING`, correlated/non-correlated subqueries, and aggregrate functions (`COUNT`, `SUM`, `AVG`).
*   **Security**: Use of parameterized SQL queries to prevent SQL injection.

## Project Structure

```text
academic_progress_analyzer/
├── db.py           # MySQL Connection and execution wrapper
├── main.py         # Main CLI menu driver
├── mentor.py       # Mentor registration and roadmap creation operations
├── progress.py     # SQL-heavy analytics queries for reporting progress
├── roadmap.py      # Roadmap, phase, and task querying logic
├── student.py      # Student registration and progress updating logic
├── utils.py        # CLI styling and ASCII table generation tools
├── app.py          # Flask web interface
├── templates/      # HTML pages for the web interface
├── static/         # CSS for the web interface
├── setup.sql       # Database schema creation and sample data seeding
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1. Database Configuration
1. Make sure you have **MySQL Server** installed and running on your machine.
2. Open your MySQL client (e.g., MySQL Workbench, DBeaver, or terminal `mysql -u root -p`).
3. Run or source the `setup.sql` file to create the database, tables, and populate it with sample data:
   ```sql
   SOURCE path/to/academic_progress_analyzer/setup.sql;
   ```
4. Set your MySQL credentials as environment variables (they are read in `db.py`, so no password is stored in the code):
   ```bash
   # macOS / Linux
   export DB_PASSWORD="your_mysql_password"
   # Windows (PowerShell)
   $env:DB_PASSWORD="your_mysql_password"
   ```
   Optional: `DB_HOST` (default `localhost`), `DB_USER` (default `root`), `DB_NAME` (default `academic_progress_analyzer`).

### 2. Python Environment Setup
1. Ensure you have Python 3.8+ installed.
2. It is recommended to use a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```
3. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Running the Application
Launch the terminal application by running:
```bash
python main.py
```
Use the numeric menus to navigate through the student, mentor, and analytics portals. The database requires the `setup.sql` script to have run successfully, otherwise you will see a connection error upon startup.

### 4. Running the Web Interface (Flask)
The same features are also available in the browser:
```bash
python app.py
```
Then open `http://127.0.0.1:5000`. Pages: Home (stats), Student Dashboard, Mentor Dashboard and Analytics. Optionally set `FLASK_SECRET_KEY` in your environment; otherwise a random key is generated on each start.
