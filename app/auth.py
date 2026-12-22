import re, sqlite3, time
from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from .db import get_db

bp = Blueprint("auth", __name__)
_failures = {}  # per-process throttle; use a shared store if you scale out
_DUMMY = generate_password_hash("dummy-password")

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

def throttled(ip):
    recent = [t for t in _failures.get(ip, []) if time.time() - t < 300]
    _failures[ip] = recent
    return len(recent) >= 10

@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", name) or len(password) < 10:
            flash("Use 3-30 letters, numbers or _ and a password of 10+ characters.")
        else:
            try:
                db = get_db()
                db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                           (name, generate_password_hash(password)))
                db.commit()
                flash("Account created. Log in to continue.")
                return redirect(url_for("auth.login"))
            except sqlite3.IntegrityError:
                flash("That username is taken.")
    return render_template("auth.html", mode="Sign up")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if throttled(request.remote_addr):
            flash("Too many attempts. Wait five minutes.")
        else:
            user = get_db().execute("SELECT * FROM users WHERE username = ?",
                                    (request.form.get("username", ""),)).fetchone()
            stored = user["password_hash"] if user else _DUMMY
            if check_password_hash(stored, request.form.get("password", "")) and user:
                session.clear()
                session.update(user_id=user["id"], username=user["username"])
                return redirect(request.args.get("next") or url_for("dashboard.home"))
            _failures.setdefault(request.remote_addr, []).append(time.time())
            flash("Wrong username or password.")
    return render_template("auth.html", mode="Log in")

@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
