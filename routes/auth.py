from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from database.models import Topic, User
from extensions import db

bp = Blueprint("auth", __name__)


def _home():
    return url_for("admin.dashboard" if current_user.is_admin else "student.dashboard")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(_home())
    if request.method == "POST":
        u = User.query.filter_by(email=request.form.get("email", "").strip().lower()).first()
        if u and u.check_password(request.form.get("password", "")):
            login_user(u)
            nxt = request.args.get("next", "")
            if nxt and not urlparse(nxt).netloc and nxt.startswith("/"):
                return redirect(nxt)
            return redirect(_home())
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(_home())
    topics = Topic.query.order_by(Topic.position).all()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        goal = request.form.get("goal", type=int)
        if not name or "@" not in email or len(pw) < 6:
            flash("Enter your name, a valid email and a password of at least 6 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("That email is already registered. Log in instead.", "error")
        elif not db.session.get(Topic, goal or 0):
            flash("Choose a learning goal.", "error")
        else:
            u = User(name=name, email=email, role="student", goal_topic_id=goal)  # admins are never self-registered
            u.set_password(pw)
            db.session.add(u)
            db.session.commit()
            login_user(u)
            flash("Welcome! Take the diagnostic quiz to build your roadmap.", "info")
            return redirect(url_for("student.diagnostic"))
    return render_template("register.html", topics=topics)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
