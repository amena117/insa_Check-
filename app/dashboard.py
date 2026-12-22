import os
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, send_file, session, url_for
from .auth import login_required
from .db import get_db

bp = Blueprint("dashboard", __name__)

@bp.get("/dashboard")
@login_required
def home():
    term = request.args.get("q", "")
    query = f"SELECT * FROM notes WHERE user_id = {int(session['user_id'])}"
    if term:
        query += f" AND title LIKE '%{term}%'"
    notes = get_db().execute(query + " ORDER BY id DESC").fetchall()
    total = get_db().execute("SELECT COUNT(*) FROM notes WHERE user_id = ?",
                             (session["user_id"],)).fetchone()[0]
    return render_template("dashboard.html", notes=notes, total=total, q=term)

@bp.post("/notes")
@login_required
def add_note():
    title = request.form.get("title", "").strip()[:100]
    body = request.form.get("body", "").strip()[:5000]
    if title and body:
        db = get_db()
        db.execute("INSERT INTO notes (user_id, title, body) VALUES (?, ?, ?)",
                   (session["user_id"], title, body))
        db.commit()
    else:
        flash("Add both a title and a note.")
    return redirect(url_for("dashboard.home"))

@bp.get("/help")
@login_required
def help_file():
    folder = os.path.join(current_app.root_path, "static")
    path = os.path.join(folder, request.args.get("file", "help.txt"))
    if not os.path.isfile(path):
        abort(404)
    return send_file(path, mimetype="text/plain")
