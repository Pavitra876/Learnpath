"""Adaptive roadmap: prerequisite graph, diagnostic-based generation, dynamic status updates."""
import heapq

from flask import current_app

from database.models import Activity, Material, RoadmapItem, Topic
from extensions import db


# ---------- graph helpers ----------
def graph():
    topics = {t.id: t for t in Topic.query.order_by(Topic.position)}
    prereqs = {tid: {p.id for p in t.prereqs} for tid, t in topics.items()}
    return topics, prereqs


def required_topics(goal_id, prereqs):
    """The goal plus every transitive prerequisite (DFS)."""
    seen, stack = set(), [goal_id]
    while stack:
        t = stack.pop()
        if t not in seen:
            seen.add(t)
            stack.extend(prereqs.get(t, ()))
    return seen


def topo_order(nodes, prereqs, topics, revise=frozenset()):
    """Kahn's algorithm. Among ready topics, revision topics go first, then curriculum position."""
    indeg = {n: len(prereqs[n] & nodes) for n in nodes}
    key = lambda n: (0 if n in revise else 1, topics[n].position, n)
    heap = [(key(n), n) for n in nodes if indeg[n] == 0]
    heapq.heapify(heap)
    out = []
    while heap:
        _, n = heapq.heappop(heap)
        out.append(n)
        for m in nodes:
            if n in prereqs[m]:
                indeg[m] -= 1
                if indeg[m] == 0:
                    heapq.heappush(heap, (key(m), m))
    return out


def has_cycle(topic_id, new_prereq_ids):
    """True if giving `topic_id` these prerequisites would create a cycle."""
    _, prereqs = graph()
    prereqs[topic_id] = set(new_prereq_ids)
    return len(topo_order(set(prereqs), prereqs, {t: Topic.query.get(t) for t in prereqs})) != len(prereqs)


# ---------- diagnostic quiz ----------
def diagnostic_questions(user):
    """Diagnostic questions for every topic the goal depends on, in learning order."""
    topics, prereqs = graph()
    req = required_topics(user.goal_topic_id, prereqs)
    order = topo_order(req, prereqs, topics)
    out = []
    for tid in order:
        qs = [q for q in topics[tid].questions if q.is_diagnostic]
        out.append((topics[tid], qs))
    return out


# ---------- generation ----------
def generate(user, diag):
    """Build the personal roadmap from diagnostic scores {topic_id: percent}.

    - known topics (score >= DIAG_KNOWN) are skipped (marked completed)
    - partial topics become revision topics
    - a prerequisite of a *known* topic that the student did not demonstrate is inserted as revision
    - everything is ordered topologically so prerequisites always come first
    """
    cfg = current_app.config
    topics, prereqs = graph()
    required = required_topics(user.goal_topic_id, prereqs)
    known = {t for t in required if diag.get(t, 0) >= cfg["DIAG_KNOWN"]}
    partial = {t for t in required if t not in known and diag.get(t, 0) >= cfg["DIAG_PARTIAL"]}
    inserted = {p for t in known for p in prereqs[t] if p not in known and p not in partial}
    revise = partial | inserted

    RoadmapItem.query.filter_by(user_id=user.id).delete()
    for pos, tid in enumerate(topo_order(required, prereqs, topics, revise)):
        pct = diag.get(tid, 0)
        if tid in known:
            status, why = "completed", f"Skipped: diagnostic score {pct:.0f}%"
        elif tid in partial:
            status, why = "needs_revision", f"Revision: diagnostic score {pct:.0f}% shows partial knowledge"
        elif tid in inserted:
            status, why = "needs_revision", "Prerequisite gap: needed for a topic you answered correctly"
        elif tid == user.goal_topic_id:
            status, why = "locked", "Your goal"
        else:
            status, why = "locked", f"Prerequisite for your goal (diagnostic {pct:.0f}%)"
        db.session.add(RoadmapItem(user_id=user.id, topic_id=tid, position=pos, status=status, reason=why))
    user.diagnostic_done = True
    db.session.flush()
    refresh_statuses(user)


# ---------- dynamic status ----------
def refresh_statuses(user):
    """Not-yet-started topics are 'available' only when every prerequisite is completed."""
    _, prereqs = graph()
    items = {i.topic_id: i for i in RoadmapItem.query.filter_by(user_id=user.id)}
    for i in items.values():
        if i.status in ("locked", "available"):
            ready = all(items[p].status == "completed" for p in prereqs[i.topic_id] if p in items)
            i.status = "available" if ready else "locked"


def _item(user, topic_id):
    return RoadmapItem.query.filter_by(user_id=user.id, topic_id=topic_id).first()


def on_quiz(user, topic_id, score):
    """Called after every quiz: update that topic, then unlock/re-lock its dependents."""
    cfg = current_app.config
    item = _item(user, topic_id)
    if not item:
        return None
    old = item.status
    if score >= cfg["COMPLETE_AT"]:
        item.status = "completed"
    elif score >= cfg["REVISE_BELOW"]:
        item.status = "in_progress"
    else:
        item.status = "needs_revision"
    db.session.flush()
    refresh_statuses(user)
    return old, item.status


def on_material(user, topic_id):
    item = _item(user, topic_id)
    if item and item.status == "available":
        item.status = "in_progress"


# ---------- views ----------
def next_step(user):
    for i in user.roadmap:
        if i.status in ("needs_revision", "in_progress", "available"):
            return i
    return None


def roadmap_view(user):
    topics, prereqs = graph()
    from services.tracking import topic_stats
    stats = topic_stats(user.id)
    done = {}
    for a in Activity.query.filter_by(user_id=user.id):
        done.setdefault(a.topic_id, set()).add(a.material_id)
    totals = {}
    for m in Material.query:
        totals[m.topic_id] = totals.get(m.topic_id, 0) + 1
    rows = []
    for i in user.roadmap:
        s = stats.get(i.topic_id, {})
        rows.append({"item": i, "topic": i.topic, "status": i.status, "reason": i.reason,
                     "prereqs": [topics[p].name for p in sorted(prereqs[i.topic_id])],
                     "mastery": s.get("mastery"),
                     "mats_done": len(done.get(i.topic_id, ())), "mats_total": totals.get(i.topic_id, 0)})
    n_done = sum(1 for r in rows if r["status"] == "completed")
    return rows, n_done
