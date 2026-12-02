"""Student activity tracking: topic-wise mastery, strong/weak topics, learning history."""
from flask import current_app

from database.models import Activity, Attempt, Topic


def ewma(scores, alpha):
    """Exponentially weighted mastery: recent quizzes count more than old ones."""
    m = None
    for s in scores:
        m = s if m is None else alpha * s + (1 - alpha) * m
    return m


def topic_stats(user_id):
    """{topic_id: {mastery, attempts, last_score, best, time_min, last_at}}"""
    alpha = current_app.config["EWMA_ALPHA"]
    scores, stats = {}, {}

    def row(tid):
        return stats.setdefault(tid, {"mastery": None, "attempts": 0, "last_score": None,
                                      "best": None, "time_min": 0.0, "last_at": None})

    for a in Attempt.query.filter_by(user_id=user_id).order_by(Attempt.created_at, Attempt.id):
        r = row(a.topic_id)
        scores.setdefault(a.topic_id, []).append(a.score)
        r["attempts"] += 1
        r["last_score"] = a.score
        r["best"] = a.score if r["best"] is None else max(r["best"], a.score)
        r["time_min"] += (a.time_spent_sec or 0) / 60
        r["last_at"] = a.created_at
    for tid, sc in scores.items():
        stats[tid]["mastery"] = ewma(sc, alpha)
    for act in Activity.query.filter_by(user_id=user_id):
        r = row(act.topic_id)
        r["time_min"] += act.time_spent_min or 0
        if r["last_at"] is None or act.created_at > r["last_at"]:
            r["last_at"] = act.created_at
    return stats


def profile(user):
    cfg = current_app.config
    stats = topic_stats(user.id)
    topics = {t.id: t for t in Topic.query}
    rated = [(tid, s["mastery"]) for tid, s in stats.items() if s["mastery"] is not None and tid in topics]
    weak = [{"topic": topics[t], "mastery": m} for t, m in sorted(rated, key=lambda x: x[1]) if m < cfg["WEAK_BELOW"]]
    strong = [{"topic": topics[t], "mastery": m} for t, m in sorted(rated, key=lambda x: -x[1]) if m >= cfg["STRONG_ABOVE"]]

    attempts = Attempt.query.filter_by(user_id=user.id, is_diagnostic=False).order_by(Attempt.created_at).all()
    acts = Activity.query.filter_by(user_id=user.id).order_by(Activity.created_at).all()
    all_attempts = Attempt.query.filter_by(user_id=user.id).count()

    history = [{"at": a.created_at, "kind": "quiz", "title": f"Quiz: {a.topic.name}",
                "detail": f"{a.score:.0f}% (attempt {a.attempt_no})"} for a in attempts]
    history += [{"at": x.created_at, "kind": x.material.kind, "title": x.material.title,
                 "detail": f"{x.time_spent_min:.0f} min"} for x in acts]
    history.sort(key=lambda h: h["at"], reverse=True)

    total_min = sum(s["time_min"] for s in stats.values())
    return {
        "stats": stats, "weak": weak, "strong": strong,
        "quizzes_taken": len(attempts), "attempts_total": all_attempts,
        "avg_score": sum(a.score for a in attempts) / len(attempts) if attempts else None,
        "total_min": total_min, "materials_done": len({x.material_id for x in acts}),
        "scores": [a.score for a in attempts][-12:], "history": history[:10],
    }


def sparkline(values, w=260, h=60, pad=6):
    """SVG polyline points for a 0-100 series."""
    if len(values) < 2:
        return ""
    step = (w - 2 * pad) / (len(values) - 1)
    return " ".join(f"{pad + i * step:.1f},{h - pad - (v / 100) * (h - 2 * pad):.1f}" for i, v in enumerate(values))
