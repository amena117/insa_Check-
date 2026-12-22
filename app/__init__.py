import os, secrets
from flask import Flask, abort, redirect, request, session, url_for
from .db import close_db, init_db

def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get("DATABASE", os.path.join(app.instance_path, "app.db")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    app.config.update(config or {})
    os.makedirs(app.instance_path, exist_ok=True)
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

    @app.before_request
    def csrf_protect():
        if request.method == "POST":
            token = session.get("csrf", "")
            if not token or not secrets.compare_digest(token.encode(), request.form.get("csrf", "").encode()):
                abort(400)

    @app.context_processor
    def csrf_context():
        session.setdefault("csrf", secrets.token_hex(16))
        return {"csrf": session["csrf"]}

    @app.after_request
    def headers(resp):
        resp.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        return resp

    from .auth import bp as auth_bp
    from .dashboard import bp as dash_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(dash_bp)
    app.add_url_rule("/", "index", lambda: redirect(url_for("dashboard.home")))
    return app
