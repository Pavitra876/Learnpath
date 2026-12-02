"""Upgrade an EXISTING database to the personalised-content version. Keeps all students and progress.

    python -m database.upgrade

  * creates the new question_response table and the question.difficulty column
  * gives every topic a beginner / intermediate / advanced video, notes and exercise
  * renames existing materials to show their level
Safe to run more than once. After running it, press "Retrain model" in the admin panel.
"""
from sqlalchemy import inspect, text

from database import seed_data as sd
from database.models import Material, Topic
from extensions import db

OLD_PREFIX = {"video": "Video lesson", "notes": "Concise notes", "exercise": "Practice set"}
NEW_PREFIX = {"video": "Video lesson", "notes": "Notes", "exercise": "Practice set"}


def upgrade():
    db.create_all()                                   # creates question_response if missing
    added_col = "difficulty" not in {c["name"] for c in inspect(db.engine).get_columns("question")}
    if added_col:
        db.session.execute(text("ALTER TABLE question ADD COLUMN difficulty INTEGER DEFAULT 2"))
        db.session.commit()
        for t in Topic.query:                         # tag by position: basic -> harder
            for n, q in enumerate(sorted(t.questions, key=lambda q: q.id)):
                q.difficulty = sd.QUESTION_DIFFICULTY[min(n, len(sd.QUESTION_DIFFICULTY) - 1)]
        db.session.commit()

    new_mats = 0
    for t in Topic.query:
        for m in t.materials:                         # "Video lesson: X" -> "Video lesson (beginner): X"
            pre = OLD_PREFIX.get(m.kind)
            if pre and m.title.startswith(pre + ": "):
                m.title = f"{NEW_PREFIX[m.kind]} ({sd.LEVEL_TAG[m.difficulty]}): {m.title[len(pre) + 2:]}"
        url = next((m.url for m in t.materials if m.kind == "notes" and m.url), "")
        have = {(m.kind, m.difficulty) for m in t.materials}
        for kind, title, d, mins, u, desc in sd.materials_for(t.name, t.description, t.difficulty, url):
            if kind != "quiz" and (kind, d) not in have:
                db.session.add(Material(topic_id=t.id, kind=kind, title=title, difficulty=d, duration_min=mins,
                                        url=u, description=desc))
                new_mats += 1
    db.session.commit()
    return added_col, new_mats


if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        col, n = upgrade()
        print(f"Upgrade done: question difficulty {'added' if col else 'already present'}, {n} new level materials.")
        print("Now open Admin -> Retrain model.")
