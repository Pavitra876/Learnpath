"""Offline evaluation: every model recommends K materials from each student's past and is scored
on the materials the student really completed afterwards (time-based 80/20 split per student).

Run:  python -m ml.evaluate        (or the "Run evaluation" button in the admin panel)
"""
import json
import os
from collections import defaultdict

import numpy as np

from database.models import Activity, Attempt, Material, Topic
from ml import ranker
from ml.baselines import (CollaborativeRec, ContentRec, PopularityRec, RandomRec,
                          ndcg_at_k, precision_at_k, recall_at_k)
from ml.features import ContentIndex
from ml.sequence_model import new_model
from services import personalize
from services.tracking import ewma


def run(config, k=5, test_frac=0.2, min_len=8):
    topics = {t.id: t for t in Topic.query}
    materials = [{"id": m.id, "topic_id": m.topic_id, "topic": topics[m.topic_id].name, "title": m.title,
                  "kind": m.kind, "difficulty": m.difficulty, "description": m.description or ""}
                 for m in Material.query.order_by(Material.id)]
    ids = [m["id"] for m in materials]
    kind_of = {m["id"]: m["kind"] for m in materials}

    seqs, times = defaultdict(list), defaultdict(list)
    for a in Activity.query.order_by(Activity.user_id, Activity.created_at, Activity.id):
        seqs[a.user_id].append(a.material_id)
        times[a.user_id].append(a.created_at)
    train, test, cutoff = {}, {}, {}
    for u, s in seqs.items():
        if len(s) < min_len:
            continue
        n = max(1, round(len(s) * test_frac))
        train[u], test[u], cutoff[u] = s[:-n], set(s[-n:]), times[u][-n]
    if len(train) < 5:
        raise ValueError("Need at least 5 students with 8+ completed materials. Run the seed script first.")

    attempts = defaultdict(list)
    for a in Attempt.query.order_by(Attempt.created_at):
        attempts[a.user_id].append(a)

    used = {m["topic_id"] for m in materials if m["id"] in {i for s in train.values() for i in s}}
    all_ids = ids
    materials = [m for m in materials if m["topic_id"] in used]   # candidates: topics the cohort has studied
    ids = [m["id"] for m in materials]
    index = ContentIndex(materials)
    lstm = new_model(all_ids, config["SEQ_LEN"])
    lstm.fit(list(train.values()))

    baselines = [RandomRec(), PopularityRec(), ContentRec(index), CollaborativeRec()]
    for b in baselines:
        b.fit(train, materials)

    def lstm_rec(history, exclude, kk):
        sc = lstm.predict_scores(history)
        return sorted((i for i in ids if i not in exclude), key=lambda i: (-sc[i], i))[:kk]

    def hybrid_rec(history, exclude, kk, user):
        by_topic = defaultdict(list)
        for a in attempts[user]:
            if a.created_at < cutoff[user]:
                by_topic[a.topic_id].append(a.score)
        mastery = {t: ewma(s, config["EWMA_ALPHA"]) / 100 for t, s in by_topic.items()}
        weakness = {t: 1 - m for t, m in mastery.items()}
        top = ranker.rank(materials, set(exclude), lstm.predict_scores(history), weakness, mastery, {},
                          index.sims_from_history(history), config["RANK_WEIGHTS"], kk,
                          personalize.style_affinity([kind_of[i] for i in history if i in kind_of]))
        return [r["id"] for r in top]

    systems = [(b.name, lambda h, e, kk, u, b=b: b.recommend(h, e, kk)) for b in baselines]
    systems += [("LSTM only", lambda h, e, kk, u: lstm_rec(h, e, kk)), ("Hybrid ranker (LSTM + weakness + difficulty)", hybrid_rec)]

    rows = []
    for name, fn in systems:
        P, R, N = [], [], []
        for u in train:
            rec = fn(train[u], set(train[u]), k, u)
            P.append(precision_at_k(rec, test[u], k))
            R.append(recall_at_k(rec, test[u], k))
            N.append(ndcg_at_k(rec, test[u], k))
        rows.append({"model": name, f"precision@{k}": round(float(np.mean(P)), 4),
                     f"recall@{k}": round(float(np.mean(R)), 4), f"ndcg@{k}": round(float(np.mean(N)), 4)})
    result = {"k": k, "students": len(train), "sequence_model": lstm.kind, "rows": rows}
    with open(os.path.join(config["MODEL_DIR"], "evaluation.json"), "w") as f:
        json.dump(result, f, indent=2)
    return result


def load_last(config):
    p = os.path.join(config["MODEL_DIR"], "evaluation.json")
    return json.load(open(p)) if os.path.exists(p) else None


if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        res = run(app.config)
    k = res["k"]
    print(f"\nEvaluation on {res['students']} students (sequence model: {res['sequence_model']}), K={k}\n")
    print(f"{'Model':46s} P@{k:<7d} R@{k:<7d} NDCG@{k}")
    for r in res["rows"]:
        print(f"{r['model']:46s} {r[f'precision@{k}']:<9.4f} {r[f'recall@{k}']:<9.4f} {r[f'ndcg@{k}']:.4f}")
