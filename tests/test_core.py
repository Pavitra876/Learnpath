"""Smoke tests: python -m pytest tests  (or python tests/test_core.py)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

from app import app
from database.models import Question, Topic, User, RoadmapItem

app.config.update(WTF_CSRF_ENABLED=False, TESTING=True)


def login(c, email, pw):
    return c.post("/login", data={"email": email, "password": pw}, follow_redirects=True)


def test_student_flow():
    c = app.test_client()
    assert b"Hi Demo" in login(c, "student@demo.com", "student123").data
    for url in ("/dashboard", "/roadmap", "/materials", "/progress", "/api/recommendations"):
        assert c.get(url).status_code == 200, url
    assert c.get("/admin/").status_code == 403
    with app.app_context():
        t = Topic.query.filter_by(name="Python Fundamentals").first()
        data = {f"q{q.id}": q.answer for q in t.questions}
        tid = t.id
    r = c.post(f"/quiz/{tid}", data=data, follow_redirects=True)
    assert b"100%" in r.data


def test_diagnostic_builds_roadmap():
    c = app.test_client()
    login(c, "newbie@demo.com", "student123")
    assert b"Diagnostic quiz" in c.get("/diagnostic").data
    with app.app_context():
        u = User.query.filter_by(email="newbie@demo.com").first()
        qs = Question.query.filter_by(is_diagnostic=True).all()
        topics = {t.id: t for t in Topic.query}
        known = {"Python Fundamentals", "NumPy"}
        data = {f"q{q.id}": (q.answer if topics[q.topic_id].name in known else (q.answer + 1) % len(q.options)) for q in qs}
    c.post("/diagnostic", data=data, follow_redirects=True)
    with app.app_context():
        items = {i.topic.name: i.status for i in RoadmapItem.query.filter_by(user_id=u.id)}
    assert items["Python Fundamentals"] == "completed" and items["NumPy"] == "completed"
    assert items["Pandas"] in ("available", "needs_revision")
    assert items["Capstone Project"] == "locked"


def test_admin_pages():
    c = app.test_client()
    login(c, "admin@demo.com", "admin123")
    for url in ("/admin/", "/admin/students", "/admin/students/1", "/admin/topics", "/admin/topics/1", "/admin/topics/new",
               "/admin/materials", "/admin/materials/1", "/admin/materials/new", "/admin/quizzes", "/admin/questions/1"):
        assert c.get(url).status_code == 200, url


if __name__ == "__main__":
    test_student_flow(); test_diagnostic_builds_roadmap(); test_admin_pages(); print("all passed")
