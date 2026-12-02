"""Per-student personalisation: level, learning pack (which video/notes/exercise), adaptive quiz questions."""
import random
from collections import Counter

from database.models import Activity, Question, QuestionResponse
from services import tracking

LEVEL_TAG = {1: "beginner", 2: "intermediate", 3: "advanced"}


def level_for(mastery):
    """Mastery percent -> content level 1-3 (unassessed topics start at beginner)."""
    if mastery is None:
        return 1
    return 1 if mastery < 55 else 2 if mastery < 80 else 3


def style_affinity(kinds):
    """Share of each material type the student actually completes, scaled 0-1 (empty if no history)."""
    c = Counter(kinds)
    top = max(c.values(), default=0)
    return {k: v / top for k, v in c.items()} if top else {}


def learning_pack(user, topic):
    """The materials this student should use for this topic, at their level, in their preferred order."""
    stats = tracking.topic_stats(user.id).get(topic.id, {})
    mastery = stats.get("mastery")
    lvl = level_for(mastery)
    acts = Activity.query.filter_by(user_id=user.id).all()
    done = {a.material_id for a in acts}
    affinity = style_affinity([a.material.kind for a in acts])
    items = []
    for kind in sorted(("video", "notes", "exercise"), key=lambda k: -affinity.get(k, 0)):  # stable: ties keep default order
        opts = [m for m in topic.materials if m.kind == kind]
        if not opts:
            continue
        pool = [m for m in opts if m.id not in done] or opts
        m = min(pool, key=lambda m: (abs(m.difficulty - lvl), m.difficulty))
        items.append((m, m.id in done))
    why = ("You have not taken a quiz on this topic yet, so we start at beginner level." if mastery is None
           else f"Your mastery here is {mastery:.0f}%, so we chose {LEVEL_TAG[lvl]}-level material.")
    quiz = next((m for m in topic.materials if m.kind == "quiz"), None)
    return {"level": lvl, "tag": LEVEL_TAG[lvl], "why": why, "items": items, "quiz": quiz,
            "quiz_done": bool(quiz and quiz.id in done), "mastery": mastery}


def pick_questions(user, topic):
    """Adaptive quiz: questions missed before come first, then those closest to the student's level."""
    pool = list(topic.questions)
    mastery = tracking.topic_stats(user.id).get(topic.id, {}).get("mastery")
    target = level_for(mastery) if mastery is not None else 2
    n = len(pool) if len(pool) <= 3 else max(3, round(len(pool) * 0.75))
    last = {}
    for r in QuestionResponse.query.filter_by(user_id=user.id).order_by(QuestionResponse.created_at, QuestionResponse.id):
        last[r.question_id] = r.correct
    pool.sort(key=lambda q: (0 if last.get(q.id) is False else 1, abs((q.difficulty or 2) - target), random.random()))
    chosen = pool[:n]
    random.shuffle(chosen)
    return target, chosen
