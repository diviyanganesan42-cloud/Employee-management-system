
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    render_template,
    render_template_string,
    request,
    redirect,
    url_for,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)
app.secret_key = "change-this-to-a-random-secret-key"

# Database path
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "employee.db"
TEMPLATE_DIR = BASE_DIR / "templates"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database and default admin
def create_database():
    with get_db_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT
            )
        """)

        admin = conn.execute(
            "SELECT id FROM admins WHERE username = ?",
            ("admin",)
        ).fetchone()

        if admin is None:
            conn.execute(
                """
                INSERT INTO admins (username, password)
                VALUES (?, ?)
                """,
                (
                    "admin",
                    generate_password_hash("Admin@123")
                )
            )


# Template helper
def template_exists(filename):
    return (TEMPLATE_DIR / filename).is_file()


# Login
@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db_connection() as conn:
            admin = conn.execute(
                "SELECT * FROM admins WHERE username = ?",
                (username,)
            ).fetchone()

        if admin and check_password_hash(
            admin["password"], password
        ):
            session["admin"] = admin["username"]
            return redirect(url_for("dashboard"))

        error = "Invalid username or password"

    return render_template("login.html", error=error)


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))

    with get_db_connection() as conn:
        total_employees = conn.execute(
            "SELECT COUNT(*) FROM employees"
        ).fetchone()[0]

    return render_template(
        "dashboard.html",
        total_employees=total_employees
    )


# Add employee
@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    if "admin" not in session:
        return redirect(url_for("login"))

    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        department = request.form.get("department", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not department or not phone:
            error = "Please fill all required fields."
        else:
            with get_db_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO employees
                    (name, department, phone, email)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, department, phone, email)
                )

            return redirect(url_for("view_employees"))

    return render_template("add_employee.html", error=error)


# View employees
@app.route("/employees")
def view_employees():
    if "admin" not in session:
        return redirect(url_for("login"))

    with get_db_connection() as conn:
        employees = conn.execute(
            "SELECT * FROM employees ORDER BY id DESC"
        ).fetchall()

    # Support either of the two common template filenames
    if template_exists("view_employees.html"):
        page = "view_employees.html"
    elif template_exists("employees.html"):
        page = "employees.html"
    else:
        return (
            "Template missing: create "
            "templates/view_employees.html",
            500
        )

    return render_template(page, employees=employees)


# Search employees by ID, name, department, phone or email
@app.route("/search-employee", methods=["GET", "POST"])
def search_employee():
    if "admin" not in session:
        return redirect(url_for("login"))

    employees = []
    search_query = ""
    searched = False

    if request.method == "POST":
        search_query = request.form.get(
            "search_query", ""
        ).strip()
        searched = True

        if search_query:
            pattern = f"%{search_query}%"

            with get_db_connection() as conn:
                employees = conn.execute(
                    """
                    SELECT * FROM employees
                    WHERE CAST(id AS TEXT) = ?
                       OR name LIKE ?
                       OR department LIKE ?
                       OR phone LIKE ?
                       OR email LIKE ?
                    ORDER BY id DESC
                    """,
                    (
                        search_query,
                        pattern,
                        pattern,
                        pattern,
                        pattern
                    )
                ).fetchall()

    # Search page must be created in templates
    if template_exists("search_employee.html"):
        return render_template(
            "search_employee.html",
            employees=employees,
            search_query=search_query,
            searched=searched
        )

    # Temporary fallback if the search HTML file is missing
    return render_template_string("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1">
            <title>Search Employees</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    margin: 35px;
                    background: #f1f5f9;
                    color: #172554;
                }
                .card {
                    background: white;
                    padding: 24px;
                    border-radius: 12px;
                    max-width: 1000px;
                    margin: auto;
                }
                input {
                    padding: 11px;
                    width: 65%;
                    max-width: 400px;
                }
                button, .link {
                    padding: 11px 16px;
                    background: #2563eb;
                    color: white;
                    border: 0;
                    border-radius: 6px;
                    text-decoration: none;
                    cursor: pointer;
                }
                table {
                    border-collapse: collapse;
                    width: 100%;
                    margin-top: 20px;
                }
                th, td {
                    padding: 10px;
                    border: 1px solid #ddd;
                    text-align: left;
                }
                th { background: #dbeafe; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>Search Employees</h1>

                <form method="POST"
                      action="{{ url_for('search_employee') }}">
                    <input name="search_query"
                           placeholder="Enter ID, name, department or phone"
                           value="{{ search_query }}">
                    <button type="submit">Search</button>
                </form>

                <p>
                    <a class="link"
                       href="{{ url_for('view_employees') }}">
                       View All Employees
                    </a>
                    <a class="link"
                       href="{{ url_for('dashboard') }}">
                       Dashboard
                    </a>
                </p>

                {% if searched %}
                    {% if employees %}
                        <table>
                            <tr>
                                <th>ID</th>
                                <th>Name</th>
                                <th>Department</th>
                                <th>Phone</th>
                                <th>Email</th>
                            </tr>
                            {% for emp in employees %}
                            <tr>
                                <td>{{ emp['id'] }}</td>
                                <td>{{ emp['name'] }}</td>
                                <td>{{ emp['department'] }}</td>
                                <td>{{ emp['phone'] }}</td>
                                <td>{{ emp['email'] or '-' }}</td>
                            </tr>
                            {% endfor %}
                        </table>
                    {% else %}
                        <p>No matching employee found.</p>
                    {% endif %}
                {% endif %}
            </div>
        </body>
        </html>
    """,
        employees=employees,
        search_query=search_query,
        searched=searched
    )

# Update Employee
@app.route("/update_employee/<int:employee_id>", methods=["GET", "POST"])
def update_employee(employee_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    with get_db_connection() as conn:
        employee = conn.execute(
            "SELECT * FROM employees WHERE id = ?",
            (employee_id,)
        ).fetchone()

        if employee is None:
            return "Employee not found", 404

        error = None

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            department = request.form.get("department", "").strip()
            phone = request.form.get("phone", "").strip()
            email = request.form.get("email", "").strip()

            if not name or not department or not phone:
                error = "Please fill all required fields."
            else:
                conn.execute(
                    """
                    UPDATE employees
                    SET name = ?, department = ?, phone = ?, email = ?
                    WHERE id = ?
                    """,
                    (name, department, phone, email, employee_id)
                )

                return redirect(url_for("view_employees"))

    return render_template(
        "update_employee.html",
        employee=employee,
        error=error
    )

@app.route("/delete_employee/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM employees WHERE id = ?",
            (employee_id,)
        )

    return redirect(url_for("view_employees"))

@app.route("/employee_details/<int:employee_id>")
def employee_details(employee_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    with get_db_connection() as conn:
        employee = conn.execute(
            "SELECT * FROM employees WHERE id = ?",
            (employee_id,)
        ).fetchone()

    if employee is None:
        return "Employee not found", 404

    return render_template(
        "employee_details.html",
        employee=employee
    )


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# Run application
if __name__ == "__main__":
    create_database()
    app.run(debug=True)
