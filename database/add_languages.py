"""Add the programming-language topics to an EXISTING database without wiping anything.

    python -m database.add_languages

Safe to run more than once: topics that already exist (matched by name) are skipped.
"""
import random

from database import seed_data as sd
from database.models import Material, Question, Topic
from extensions import db


def add_languages():
    rng = random.Random(2)
    existing = {t.name: t for t in Topic.query}
    pos = max([t.position for t in existing.values()] or [-1]) + 1
    new = []
    for name, desc, diff, url, pre in sd.LANG_TOPICS:
        if name in existing:
            continue
        t = Topic(name=name, description=desc, difficulty=diff, position=pos)
        pos += 1
        db.session.add(t)
        existing[name] = t
        new.append((t, url, pre))
    db.session.flush()
    for t, url, pre in new:
        t.prereqs = [existing[p] for p in pre]
        for kind, title, d, mins, u, mdesc in sd.materials_for(t.name, t.description, t.difficulty, url):
            db.session.add(Material(topic_id=t.id, kind=kind, title=title, difficulty=d, duration_min=mins,
                                    url=u, description=mdesc))
        for n, (text, right, wrong) in enumerate(sd.LANG_QUESTIONS[t.name]):
            opts = [right] + wrong
            rng.shuffle(opts)
            db.session.add(Question(topic_id=t.id, text=text, options=opts, answer=opts.index(right),
                                    is_diagnostic=n < 2, difficulty=sd.QUESTION_DIFFICULTY[n]))
    db.session.commit()
    return len(new)


if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        print("Added", add_languages(), "new topics.")
