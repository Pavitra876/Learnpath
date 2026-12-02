from functools import wraps

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from database.models import (KINDS, Activity, Attempt, Material, Question, QuestionResponse, RoadmapItem, Topic, User)
from extensions import db
from ml import evaluate
from ml.sequence_model import load_model
from ml.train import train_and_save
from services import roadmap, tracking

bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*a, **kw):
        if not current_user.is_admin:
            abort(403)
        return f(*a, **kw)
    return wrapper


@bp.route("/")
@admin_required
def dashboard():
    model = load_model(current_app.config["MODEL_DIR"])
    return render_template("admin/dashboard.html", model=model, ev=evaluate.load_last(current_app.config),
                           counts={"students": User.query.filter_by(role="student").count(),
                                   "topics": Topic.query.count(), "materials": Material.query.count(),
                                   "questions": Question.query.count(), "attempts": Attempt.query.count(),
                                   "activities": Activity.query.count()})


@bp.route("/model/train", methods=["POST"])
@admin_required
def train():
    try:
        info = train_and_save(current_app.config["MODEL_DIR"], current_app.config["SEQ_LEN"])
        flash(f"Model retrained ({info['kind']}, {info['n_windows']} training windows).", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("admin.dashboard"))


@bp.route("/model/evaluate", methods=["POST"])
@admin_required
def run_eval():
    try:
        evaluate.run(current_app.config)
        flash("Evaluation finished.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("admin.dashboard"))


# ---------- students ----------
@bp.route("/students")
@admin_required
def students():
    return render_template("admin/students.html", users=User.query.filter_by(role="student").order_by(User.id).all())


@bp.route("/students/<int:uid>")
@admin_required
def student(uid):
    u = db.get_or_404(User, uid)
    rows, n_done = roadmap.roadmap_view(u)
    return render_template("admin/student.html", u=u, prof=tracking.profile(u), rows=rows, n_done=n_done)


@bp.route("/students/<int:uid>/reset", methods=["POST"])
@admin_required
def reset_student(uid):
    u = db.get_or_404(User, uid)
    for M in (Attempt, Activity, RoadmapItem, QuestionResponse):
        M.query.filter_by(user_id=uid).delete()
    u.diagnostic_done = False
    db.session.commit()
    flash(f"Progress reset for {u.name}.", "success")
    return redirect(url_for("admin.student", uid=uid))


@bp.route("/students/<int:uid>/delete", methods=["POST"])
@admin_required
def delete_student(uid):
    u = db.get_or_404(User, uid)
    if u.is_admin:
        abort(400)
    db.session.delete(u)
    db.session.commit()
    flash("Student deleted.", "success")
    return redirect(url_for("admin.students"))


# ---------- topics ----------
@bp.route("/topics")
@admin_required
def topics():
    return render_template("admin/topics.html", topics=Topic.query.order_by(Topic.position).all())


@bp.route("/topics/new", methods=["GET", "POST"])
@bp.route("/topics/<int:tid>", methods=["GET", "POST"])
@admin_required
def topic_form(tid=None):
    t = db.get_or_404(Topic, tid) if tid else Topic(position=Topic.query.count())
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        pre_ids = [int(x) for x in request.form.getlist("prereqs") if int(x) != tid]
        dup = Topic.query.filter(Topic.name == name, Topic.id != (tid or 0)).first()
        if not name or dup:
            flash("Enter a unique topic name.", "error")
        elif tid and roadmap.has_cycle(tid, pre_ids):
            flash("Those prerequisites would create a cycle.", "error")
        else:
            t.name, t.description = name, request.form.get("description", "").strip()
            t.difficulty = min(3, max(1, request.form.get("difficulty", 1, type=int)))
            t.position = request.form.get("position", t.position, type=int)
            t.prereqs = Topic.query.filter(Topic.id.in_(pre_ids)).all() if pre_ids else []
            db.session.add(t)
            db.session.commit()
            flash("Topic saved.", "success")
            return redirect(url_for("admin.topics"))
    return render_template("admin/topic_form.html", t=t, others=Topic.query.filter(Topic.id != (tid or 0)).order_by(Topic.position).all())


@bp.route("/topics/<int:tid>/delete", methods=["POST"])
@admin_required
def delete_topic(tid):
    t = db.get_or_404(Topic, tid)
    for M in (Attempt, Activity, RoadmapItem):
        M.query.filter_by(topic_id=tid).delete()
    User.query.filter_by(goal_topic_id=tid).update({"goal_topic_id": None, "diagnostic_done": False})
    t.prereqs, t.dependents = [], []
    db.session.delete(t)
    db.session.commit()
    flash("Topic deleted.", "success")
    return redirect(url_for("admin.topics"))


# ---------- materials ----------
@bp.route("/materials")
@admin_required
def materials():
    return render_template("admin/materials.html", mats=Material.query.order_by(Material.topic_id, Material.id).all())


@bp.route("/materials/new", methods=["GET", "POST"])
@bp.route("/materials/<int:mid>", methods=["GET", "POST"])
@admin_required
def material_form(mid=None):
    m = db.get_or_404(Material, mid) if mid else Material()
    if request.method == "POST":
        f = request.form
        topic = db.session.get(Topic, f.get("topic_id", 0, type=int))
        if not f.get("title", "").strip() or not topic or f.get("kind") not in KINDS:
            flash("Title, topic and type are required.", "error")
        else:
            m.topic_id, m.title, m.kind = topic.id, f["title"].strip(), f["kind"]
            m.difficulty = min(3, max(1, f.get("difficulty", 1, type=int)))
            m.duration_min = max(1, f.get("duration_min", 15, type=int))
            m.url, m.description = f.get("url", "").strip(), f.get("description", "").strip()
            db.session.add(m)
            db.session.commit()
            flash("Material saved. Retrain the model to include new materials in predictions.", "success")
            return redirect(url_for("admin.materials"))
    return render_template("admin/material_form.html", m=m, kinds=KINDS, topics=Topic.query.order_by(Topic.position).all())


@bp.route("/materials/<int:mid>/delete", methods=["POST"])
@admin_required
def delete_material(mid):
    m = db.get_or_404(Material, mid)
    Activity.query.filter_by(material_id=mid).delete()
    db.session.delete(m)
    db.session.commit()
    flash("Material deleted.", "success")
    return redirect(url_for("admin.materials"))


# ---------- quizzes (questions) ----------
@bp.route("/quizzes")
@admin_required
def quizzes():
    return render_template("admin/questions.html", topics=Topic.query.order_by(Topic.position).all())


@bp.route("/quizzes/<int:tid>/new", methods=["GET", "POST"])
@bp.route("/questions/<int:qid>", methods=["GET", "POST"])
@admin_required
def question_form(tid=None, qid=None):
    q = db.get_or_404(Question, qid) if qid else Question(topic_id=tid, options=["", "", "", ""], answer=0)
    if qid:
        tid = q.topic_id
    topic = db.get_or_404(Topic, tid)
    if request.method == "POST":
        opts = [o.strip() for o in request.form.getlist("options") if o.strip()]
        ans = request.form.get("answer", 0, type=int)
        if not request.form.get("text", "").strip() or len(opts) < 2 or not 0 <= ans < len(opts):
            flash("Enter a question, at least two options and a valid correct option.", "error")
        else:
            q.text, q.options, q.answer = request.form["text"].strip(), opts, ans
            q.is_diagnostic = bool(request.form.get("is_diagnostic"))
            q.difficulty = min(3, max(1, request.form.get("difficulty", 2, type=int)))
            db.session.add(q)
            db.session.commit()
            flash("Question saved.", "success")
            return redirect(url_for("admin.quizzes") + f"#t{tid}")
    q.options = list(q.options) + [""] * (4 - len(q.options))
    return render_template("admin/question_form.html", q=q, topic=topic)


@bp.route("/questions/<int:qid>/delete", methods=["POST"])
@admin_required
def delete_question(qid):
    q = db.get_or_404(Question, qid)
    db.session.delete(q)
    db.session.commit()
    flash("Question deleted.", "success")
    return redirect(url_for("admin.quizzes"))
