"""Material ranking: combines LSTM prediction, topic weakness, relevance and difficulty fit."""
import math

STATUS_RELEVANCE = {"in_progress": 1.0, "needs_revision": 1.0, "available": 0.9,
                    "locked": 0.15, "completed": 0.25}


def _minmax(d):
    if not d:
        return {}
    lo, hi = min(d.values()), max(d.values())
    return {k: (v - lo) / (hi - lo) if hi > lo else 0.0 for k, v in d.items()}


def difficulty_fit(material_difficulty, mastery):
    """1.0 when material difficulty (1-3) matches the level implied by mastery (0-1)."""
    target = 1 + 2 * mastery
    return math.exp(-((material_difficulty - target) ** 2) / (2 * 0.8 ** 2))


def rank(materials, completed, model_scores, weakness, mastery, topic_status, content_sim, weights, k=5, style=None):
    """materials: list of dicts (id, topic_id, topic, title, difficulty, ...). Returns top-k dicts.

    weakness[topic] in 0..1 (1 = weakest), mastery[topic] in 0..1, topic_status[topic] = roadmap status
    (empty dict => no roadmap yet, relevance is neutral).
    """
    cands = [m for m in materials if m["id"] not in completed]          # filter completed items
    ms = _minmax({m["id"]: model_scores.get(m["id"], 0.0) for m in cands})
    top_sim = max((content_sim.get(m["id"], 0.0) for m in cands), default=0) or 1.0
    style = style or {}
    out = []
    for m in cands:
        t = m["topic_id"]
        if topic_status:
            status_rel = STATUS_RELEVANCE.get(topic_status.get(t), 0.3)   # 0.3: not on roadmap
        else:
            status_rel = 0.5
        comp = {
            "model": ms[m["id"]],
            "weakness": weakness.get(t, 0.5),
            "relevance": 0.65 * status_rel + 0.35 * content_sim.get(m["id"], 0.0) / top_sim,
            "difficulty": difficulty_fit(m["difficulty"], mastery.get(t, 0.3)),
            "style": style.get(m["kind"], 0.0) if style else 0.5,   # preferred material type
        }
        score = sum(weights.get(c, 0) * v for c, v in comp.items())
        out.append({**m, "score": score, "components": comp, "reason": _reason(m, comp, mastery, topic_status)})
    out.sort(key=lambda r: (-r["score"], r["id"]))
    return out[:k]


def _reason(m, comp, mastery, status):
    t = m["topic_id"]
    if status.get(t) == "needs_revision":
        return f"Revision needed in {m['topic']}"
    if t in mastery and comp["weakness"] > 0.4:
        return f"Strengthens a weak topic: {m['topic']} ({mastery[t] * 100:.0f}% mastery)"
    if comp["model"] > 0.8:
        return "Learners with a similar path took this next"
    if status.get(t) in ("in_progress", "available"):
        return f"Next on your roadmap: {m['topic']}"
    return "Matches your current level"
