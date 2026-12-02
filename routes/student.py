import random
from functools import wraps

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect, render_template,
                   request, url_for)
from flask_login import current_user, login_required

from database.models import Activity, Attempt, Material, Question, QuestionResponse, Topic
from extensions import db
from services import personalize, recommend, roadmap, tracking

bp = Blueprint("student", __name__)


def student_required(f):
    @wraps(f)
    @login_required
    def wrapper(*a, **kw):
        if current_user.is_admin:
            return redirect(url_for("admin.dashboard"))
        return f(*a, **kw)
    return wrapper


def _secs():
    return max(0, min(request.form.get("time_spent", 0, type=int), 3 * 3600))


@bp.route("/dashboard")
@student_required
def dashboard():
    prof = tracking.profile(current_user)
    rows, n_done = roadmap.roadmap_view(current_user)
    recs = recommend.recommend_for(current_user) if current_user.diagnostic_done or prof["history"] else []
    return render_template("dashboard.html", prof=prof, rows=rows, n_done=n_done, recs=recs,
                           nxt=roadmap.next_step(current_user), spark=tracking.sparkline(prof["scores"]),
                           topics=Topic.query.order_by(Topic.position).all())


@bp.route("/api/recommendations")
@student_required
def api_recommendations():
    return jsonify([{k: r[k] for k in ("id", "title", "topic", "kind", "difficulty", "score", "reason")}
                    for r in recommend.recommend_for(current_user)])


# ---------- roadmap & diagnostic ----------
@bp.route("/roadmap")
@student_required
def roadmap_page():
    rows, n_done = roadmap.roadmap_view(current_user)
    return render_template("roadmap.html", rows=rows, n_done=n_done,
                           topics=Topic.query.order_by(Topic.position).all())


@bp.route("/roadmap/goal", methods=["POST"])
@student_required
def set_goal():
    goal = db.session.get(Topic, request.form.get("goal", 0, type=int))
    if not goal:
        abort(400)
    current_user.goal_topic_id = goal.id
    current_user.diagnostic_done = False
    db.session.commit()
    flash(f"Goal set to {goal.name}. Take the diagnostic quiz to rebuild your roadmap.", "info")
    return redirect(url_for("student.diagnostic"))


@bp.route("/diagnostic", methods=["GET", "POST"])
@student_required
def diagnostic():
    if not current_user.goal_topic_id:
        flash("Choose a goal first.", "error")
        return redirect(url_for("student.roadmap_page"))
    groups = roadmap.diagnostic_questions(current_user)
    if request.method == "POST":
        per_topic = max(1, _secs() // max(1, len(groups)))
        diag = {}
        for topic, qs in groups:
            right = sum(request.form.get(f"q{q.id}", type=int) == q.answer for q in qs)
            diag[topic.id] = 100 * right / len(qs) if qs else 0
            n = Attempt.query.filter_by(user_id=current_user.id, topic_id=topic.id).count()
            db.session.add(Attempt(user_id=current_user.id, topic_id=topic.id, score=diag[topic.id], correct=right,
                                   total=len(qs), time_spent_sec=per_topic, attempt_no=n + 1, is_diagnostic=True))
        roadmap.generate(current_user, diag)
        db.session.commit()
        flash("Your roadmap is ready. Topics you already know were skipped.", "success")
        return redirect(url_for("student.roadmap_page"))
    return render_template("diagnostic.html", groups=groups)


# ---------- personal learning pack ----------
@bp.route("/topic/<int:tid>")
@student_required
def topic_pack(tid):
    topic = db.get_or_404(Topic, tid)
    item = roadmap._item(current_user, tid)
    return render_template("pack.html", topic=topic, status=item.status if item else None,
                           **personalize.learning_pack(current_user, topic))


# ---------- materials ----------
@bp.route("/materials")
@student_required
def materials():
    tid, kind = request.args.get("topic", type=int), request.args.get("kind")
    q = Material.query.order_by(Material.topic_id, Material.id)
    if tid:
        q = q.filter_by(topic_id=tid)
    if kind:
        q = q.filter_by(kind=kind)
    done = {a.material_id for a in Activity.query.filter_by(user_id=current_user.id)}
    return render_template("materials.html", mats=q.all(), done=done, tid=tid, kind=kind,
                           topics=Topic.query.order_by(Topic.position).all())


@bp.route("/material/<int:mid>")
@student_required
def material(mid):
    m = db.get_or_404(Material, mid)
    done = Activity.query.filter_by(user_id=current_user.id, material_id=mid).first()
    return render_template("material.html", m=m, done=done)


@bp.route("/material/<int:mid>/complete", methods=["POST"])
@student_required
def complete_material(mid):
    m = db.get_or_404(Material, mid)
    if m.kind == "quiz":
        return redirect(url_for("student.quiz", topic_id=m.topic_id))
    if not Activity.query.filter_by(user_id=current_user.id, material_id=mid).first():
        db.session.add(Activity(user_id=current_user.id, material_id=mid, topic_id=m.topic_id,
                                time_spent_min=round(_secs() / 60, 1)))
        roadmap.on_material(current_user, m.topic_id)
        db.session.commit()
        flash("Marked as complete.", "success")
    return redirect(url_for("student.dashboard"))


# ---------- quiz ----------
@bp.route("/quiz/<int:topic_id>", methods=["GET", "POST"])
@student_required
def quiz(topic_id):
    topic = db.get_or_404(Topic, topic_id)
    pool = list(topic.questions)
    if not pool:
        flash("This topic has no quiz questions yet.", "error")
        return redirect(url_for("student.materials", topic=topic_id))
    if request.method == "POST":
        served = set(request.form.getlist("qid", type=int))
        qs = [q for q in pool if q.id in served] or pool     # only the questions this student was shown
        results, right = [], 0
        for q in qs:
            chosen = request.form.get(f"q{q.id}", type=int)
            ok = chosen == q.answer
            right += ok
            db.session.add(QuestionResponse(user_id=current_user.id, question_id=q.id, correct=ok))
            results.append({"q": q, "chosen": chosen, "ok": ok})
        score = 100 * right / len(qs)
        n = Attempt.query.filter_by(user_id=current_user.id, topic_id=topic.id, is_diagnostic=False).count()
        db.session.add(Attempt(user_id=current_user.id, topic_id=topic.id, score=score, correct=right, total=len(qs),
                               time_spent_sec=_secs(), attempt_no=n + 1))
        qm = Material.query.filter_by(topic_id=topic.id, kind="quiz").first()
        if qm and not Activity.query.filter_by(user_id=current_user.id, material_id=qm.id).first():
            db.session.add(Activity(user_id=current_user.id, material_id=qm.id, topic_id=topic.id,
                                    time_spent_min=round(_secs() / 60, 1)))
        db.session.flush()
        change = roadmap.on_quiz(current_user, topic.id, score)
        db.session.commit()
        return render_template("quiz_result.html", topic=topic, results=results, score=score, right=right,
                               change=change, recs=recommend.recommend_for(current_user, 3))
    level, qs = personalize.pick_questions(current_user, topic)
    return render_template("quiz.html", topic=topic, qs=qs, tag=personalize.LEVEL_TAG[level])


@bp.route("/progress")
@student_required
def progress():
    prof = tracking.profile(current_user)
    topics = Topic.query.order_by(Topic.position).all()
    return render_template("progress.html", prof=prof, topics=topics)
