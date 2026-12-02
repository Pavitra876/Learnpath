"""Create the curriculum and a realistic synthetic student population (run: python -m database.seed).

Synthetic students go through the same code paths as real ones (diagnostic -> roadmap -> materials -> quizzes),
so their activity sequences are what the LSTM trains on.
"""
import random
from datetime import datetime, timedelta

from database import seed_data as sd
from database.models import Activity, Attempt, Material, Question, Topic, User
from extensions import db
from services import roadmap

DEMO = {"admin": ("admin@demo.com", "admin123"), "student": ("student@demo.com", "student123"),
        "newbie": ("newbie@demo.com", "student123")}


def seed_curriculum():
    rng = random.Random(1)
    by_name = {}
    for pos, (name, desc, diff, url, _) in enumerate(sd.TOPICS):
        t = Topic(name=name, description=desc, difficulty=diff, position=pos)
        db.session.add(t)
        by_name[name] = t
    db.session.flush()
    for name, desc, diff, url, pre in sd.TOPICS:
        t = by_name[name]
        t.prereqs = [by_name[p] for p in pre]
        for kind, title, d, mins, u, mdesc in sd.materials_for(name, desc, diff, url):
            db.session.add(Material(topic_id=t.id, kind=kind, title=title, difficulty=d, duration_min=mins,
                                    url=u, description=mdesc))
        for n, (text, right, wrong) in enumerate(sd.QUESTIONS[name]):
            opts = [right] + wrong
            rng.shuffle(opts)
            db.session.add(Question(topic_id=t.id, text=text, options=opts, answer=opts.index(right),
                                    is_diagnostic=n < 2, difficulty=sd.QUESTION_DIFFICULTY[n]))
    db.session.commit()


def _make_user(name, email, pw, role="student", goal=None):
    u = User(name=name, email=email, role=role, goal_topic_id=goal)
    u.set_password(pw)
    db.session.add(u)
    db.session.flush()
    return u


def _simulate_student(user, rng, ability, known_n, n_topics, start):
    """Diagnostic -> roadmap -> learn topics in roadmap order until the student 'stops'."""
    topics, prereqs = roadmap.graph()
    t = start
    req = roadmap.required_topics(user.goal_topic_id, prereqs)
    order = roadmap.topo_order(req, prereqs, topics)
    known = set(order[:known_n])
    diag = {}
    for tid in order:
        p = 0.9 if tid in known else 0.2 + 0.2 * ability
        correct = sum(rng.random() < p for _ in range(2))
        diag[tid] = correct / 2 * 100
        t += timedelta(minutes=rng.randint(2, 6))
        db.session.add(Attempt(user_id=user.id, topic_id=tid, score=diag[tid], correct=correct, total=2,
                               time_spent_sec=rng.randint(40, 150), attempt_no=1, is_diagnostic=True, created_at=t))
    roadmap.generate(user, diag)

    studied = 0
    for item in list(user.roadmap):
        if studied >= n_topics:
            break
        if item.status == "completed":
            continue
        topic = topics[item.topic_id]
        level = 1 if ability < 0.55 else 2 if ability < 0.8 else 3
        mats = {}
        for m in topic.materials:   # each student studies the variant closest to their level
            cur = mats.get(m.kind)
            if cur is None or abs(m.difficulty - level) < abs(cur.difficulty - level):
                mats[m.kind] = m
        t += timedelta(hours=rng.randint(4, 40))
        kinds = ["video", "notes", "exercise"]
        if rng.random() < 0.2:
            kinds[0], kinds[1] = kinds[1], kinds[0]
        for kind in kinds:
            if rng.random() < 0.92:
                t += timedelta(minutes=rng.randint(20, 90))
                db.session.add(Activity(user_id=user.id, material_id=mats[kind].id, topic_id=topic.id,
                                        time_spent_min=rng.randint(8, 40), created_at=t))
                roadmap.on_material(user, topic.id)
        for attempt_no in (1, 2):
            t += timedelta(minutes=rng.randint(15, 60))
            score = max(10, min(100, rng.gauss(ability * 100 - (topic.difficulty - 1) * 7 + 8 * (attempt_no - 1), 12)))
            score = round(score / 25) * 25
            db.session.add(Attempt(user_id=user.id, topic_id=topic.id, score=score, correct=int(score / 25), total=4,
                                   time_spent_sec=rng.randint(120, 420), attempt_no=attempt_no, created_at=t))
            if attempt_no == 1:
                db.session.add(Activity(user_id=user.id, material_id=mats["quiz"].id, topic_id=topic.id,
                                        time_spent_min=5, created_at=t))
            db.session.flush()
            roadmap.on_quiz(user, topic.id, score)
            if score >= 70 or rng.random() < 0.4:
                break
            t += timedelta(hours=rng.randint(2, 20))
        studied += 1
    db.session.flush()


def seed_students(n=40, seed=7):
    rng = random.Random(seed)
    goals = {t.name: t.id for t in Topic.query}
    goal_choices = ["Capstone Project"] * 5 + ["CNN", "RNN & LSTM", "Model Evaluation", "Neural Networks"]
    now = datetime.utcnow()
    for i in range(n):
        u = _make_user(f"Student {i + 1:02d}", f"student{i + 1:02d}@example.com", "student123",
                       goal=goals[rng.choice(goal_choices)])
        start = now - timedelta(days=rng.randint(45, 80))
        _simulate_student(u, rng, ability=rng.uniform(0.4, 0.95), known_n=rng.choice([0, 0, 1, 2, 3, 4]),
                          n_topics=rng.randint(4, 12), start=start)
    db.session.commit()


def seed_demo():
    rng = random.Random(99)
    goal = Topic.query.filter_by(name="Capstone Project").first().id
    _make_user("Admin", *DEMO["admin"][:1], DEMO["admin"][1], role="admin")
    s = _make_user("Demo Student", DEMO["student"][0], DEMO["student"][1], goal=goal)
    _simulate_student(s, rng, ability=0.62, known_n=1, n_topics=4, start=datetime.utcnow() - timedelta(days=21))
    _make_user("New Learner", DEMO["newbie"][0], DEMO["newbie"][1], goal=goal)  # takes the diagnostic live
    db.session.commit()


def seed_all():
    seed_curriculum()
    seed_students()
    seed_demo()


if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_all()
        print("Seeded:", User.query.count(), "users,", Topic.query.count(), "topics,",
              Material.query.count(), "materials,", Activity.query.count(), "activities")
