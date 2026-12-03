import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY" )


DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "univdb")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD")

# administrator account
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")


def get_connection():
    return psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                            user=DB_USER, password=DB_PASSWORD)


def select(sql, params=()):
    """Run a SELECT and return all the rows."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def change(sql, params=()):
    """Run an INSERT, UPDATE or DELETE."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    cur.close()
    conn.close()


# ---------- public pages ----------

@app.route("/")
def index():
    departments = select("SELECT * FROM departments ORDER BY id")
    latest = select("SELECT * FROM announcements ORDER BY is_pinned DESC, created_at DESC LIMIT 4")

    total_students = sum(d["students"] for d in departments)
    total_teachers = sum(d["teachers"] for d in departments)
    total_graduates = sum(d["graduates"] for d in departments)

    return render_template("index.html", departments=departments, latest=latest,
                           total_students=total_students, total_teachers=total_teachers,
                           total_graduates=total_graduates)


@app.route("/departments")
def departments():
    rows = select("SELECT * FROM departments ORDER BY id")
    return render_template("departments.html", departments=rows)


@app.route("/news")
def news():
    q = request.args.get("q", "").strip()
    if q != "":
        # search in the title and in the content
        pattern = "%" + q + "%"
        items = select("SELECT * FROM announcements WHERE title ILIKE %s OR content ILIKE %s "
                       "ORDER BY is_pinned DESC, created_at DESC", (pattern, pattern))
    else:
        items = select("SELECT * FROM announcements ORDER BY is_pinned DESC, created_at DESC")
    return render_template("news.html", items=items, q=q)


@app.route("/health")
def health():
    # to check that the app and the database are working
    try:
        select("SELECT 1")
        return "OK: the application and the database are working"
    except Exception as e:
        return "ERROR: " + str(e), 500


# ---------- login ----------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == ADMIN_USER and password == ADMIN_PASSWORD:
            session["admin"] = True
            flash("You are logged in.", "success")
            return redirect(url_for("admin"))
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You are logged out.", "success")
    return redirect(url_for("index"))


# ---------- administration (only for the admin) ----------

@app.route("/admin")
def admin():
    if "admin" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))
    items = select("SELECT * FROM announcements ORDER BY is_pinned DESC, created_at DESC")
    return render_template("admin.html", items=items)


@app.route("/admin/new", methods=["GET", "POST"])
def admin_new():
    if "admin" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    announcement = {"title": "", "content": "", "is_pinned": False}
    if request.method == "POST":
        announcement = {"title": request.form["title"].strip(),
                        "content": request.form["content"].strip(),
                        "is_pinned": "is_pinned" in request.form}
        if announcement["title"] == "" or announcement["content"] == "":
            flash("Title and content are required.", "error")
        else:
            change("INSERT INTO announcements (title, content, is_pinned) VALUES (%s, %s, %s)",
                   (announcement["title"], announcement["content"], announcement["is_pinned"]))
            flash("Announcement added.", "success")
            return redirect(url_for("admin"))
    return render_template("announcement_form.html", announcement=announcement,
                           heading="New announcement", action=url_for("admin_new"))


@app.route("/admin/edit/<int:id>", methods=["GET", "POST"])
def admin_edit(id):
    if "admin" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    rows = select("SELECT * FROM announcements WHERE id = %s", (id,))
    if len(rows) == 0:
        flash("This announcement does not exist.", "error")
        return redirect(url_for("admin"))
    announcement = rows[0]

    if request.method == "POST":
        announcement = {"title": request.form["title"].strip(),
                        "content": request.form["content"].strip(),
                        "is_pinned": "is_pinned" in request.form}
        if announcement["title"] == "" or announcement["content"] == "":
            flash("Title and content are required.", "error")
        else:
            change("UPDATE announcements SET title = %s, content = %s, is_pinned = %s WHERE id = %s",
                   (announcement["title"], announcement["content"], announcement["is_pinned"], id))
            flash("Announcement updated.", "success")
            return redirect(url_for("admin"))
    return render_template("announcement_form.html", announcement=announcement,
                           heading="Edit announcement", action=url_for("admin_edit", id=id))


@app.route("/admin/delete/<int:id>", methods=["POST"])
def admin_delete(id):
    if "admin" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))
    change("DELETE FROM announcements WHERE id = %s", (id,))
    flash("Announcement deleted.", "success")
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(debug=True)
