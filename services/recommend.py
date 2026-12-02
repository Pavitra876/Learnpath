"""Top-N recommendations for one student: LSTM prediction + weakness + relevance + difficulty fit."""
from flask import current_app

from database.models import Activity, Material, Topic
from ml import ranker
from ml.features import ContentIndex
from ml.sequence_model import load_model
from services import personalize, tracking


def material_dict(m, topics):
    return {"id": m.id, "topic_id": m.topic_id, "topic": topics[m.topic_id].name, "title": m.title,
            "kind": m.kind, "difficulty": m.difficulty, "duration_min": m.duration_min,
            "description": m.description or ""}


def recommend_for(user, k=None):
    cfg = current_app.config
    k = k or cfg["TOP_K"]
    topics = {t.id: t for t in Topic.query}
    mats = [material_dict(m, topics) for m in Material.query.order_by(Material.id)]
    seq = [a.material_id for a in Activity.query.filter_by(user_id=user.id).order_by(Activity.created_at, Activity.id)]

    stats = tracking.topic_stats(user.id)
    mastery = {t: s["mastery"] / 100 for t, s in stats.items() if s["mastery"] is not None}
    weakness = {t: (1 - mastery[t]) if t in mastery else 0.5 for t in topics}
    status = {i.topic_id: i.status for i in user.roadmap}

    focus = {t for t, s in status.items() if s in ("in_progress", "needs_revision", "available")}
    focus |= {t for t, m in mastery.items() if m * 100 < cfg["WEAK_BELOW"]}
    text = " ".join(f"{topics[t].name} {topics[t].description}" for t in focus if t in topics)
    sims = ContentIndex(mats).sims_from_text(text)

    kinds = {m["id"]: m["kind"] for m in mats}
    style = personalize.style_affinity([kinds[i] for i in seq if i in kinds])

    model = load_model(cfg["MODEL_DIR"])
    scores = model.predict_scores(seq) if model else {}
    return ranker.rank(mats, set(seq), scores, weakness, mastery, status, sims, cfg["RANK_WEIGHTS"], k, style)
