# LearnPath: Personalized Learning Material Recommendation with Adaptive Roadmaps

Flask + SQLAlchemy + TensorFlow/Keras (LSTM) + scikit-learn. Students get the top 5 next materials and a
roadmap that adapts after every quiz. Administrators manage students, topics, materials and quizzes.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                                           # http://127.0.0.1:5000
```
First run creates the SQLite database, seeds 12 topics, 48 materials, 48 questions and 42 students with
realistic activity, then trains the LSTM (about a minute). No TensorFlow? A NumPy Markov model is used instead.

| Role | Login |
|---|---|
| Student with history | student@demo.com / student123 |
| New student (take the diagnostic) | newbie@demo.com / student123 |
| Administrator | admin@demo.com / admin123 |

Other commands: `flask --app app seed` (reset data), `flask --app app train`, `python -m ml.evaluate`,
`python tests/test_core.py`. For PostgreSQL set `DATABASE_URL`; always set `SECRET_KEY` in production
and run with `gunicorn app:app`.

## Structure
```
app.py                 app factory, CLI commands, first-run bootstrap
config.py              thresholds, ranking weights, DB URL
database/              models.py (SQLAlchemy), seed_data.py (curriculum), seed.py (synthetic students)
services/tracking.py   mastery (recency-weighted), strong/weak topics, time, attempts, history
services/roadmap.py    prerequisite graph, diagnostic -> roadmap, dynamic statuses
services/recommend.py  gathers a student's state and calls the ranker
ml/sequence_model.py   LSTM (Embedding -> LSTM -> Softmax) + Markov fallback, save/load
ml/ranker.py           final ranking; ml/features.py TF-IDF content features
ml/baselines.py        random, popularity, content-based, item-item CF; Precision/Recall/NDCG@K
ml/evaluate.py         time-split evaluation of all models;  ml/train.py trains on DB activity
routes/                auth.py, student.py, admin.py
templates/, static/    Jinja2 UI (custom CSS, no framework)
tests/test_core.py     smoke tests
```

## How it works
**Tracking.** Every completed material is an `Activity`; every quiz is an `Attempt` (score, time, attempt number).
Topic mastery is an exponentially weighted average of quiz scores (alpha 0.6). Below 60% is weak, 80% and above is strong.

**Recommendation.** The LSTM reads the student's last 6 completed materials and outputs a probability for
every material. The ranker removes completed items and scores the rest:
`0.40 * LSTM + 0.25 * topic weakness + 0.20 * relevance + 0.15 * difficulty fit` (weights in `config.py`).
Relevance mixes roadmap status of the topic with TF-IDF similarity to the topics being studied. Difficulty fit
compares material level (1-3) with the level implied by the student's mastery. Each result carries a plain-language reason.

**Roadmap.** Topics form a prerequisite DAG (Python, NumPy, Machine Learning, Neural Networks, CNN, Capstone...).
The goal's ancestors are the required set. The diagnostic scores each one: 75%+ is skipped, 40-74% becomes a
revision topic, and a prerequisite of a topic you answered correctly but did not demonstrate is inserted as revision.
Topics are ordered topologically (revision first among ready topics).
Statuses: locked, available, in progress, completed, needs revision. After each quiz: 70%+ completes the topic,
50-69% keeps it in progress, below 50% sends it to needs revision, and dependents unlock or re-lock automatically.

**Evaluation.** Each student's history is split 80/20 by time. All models recommend K=5 from the first part and
are scored on the held-out part. Results are on the admin overview and in `ml/artifacts/evaluation.json`.
On the synthetic data the LSTM is clearly ahead of the baselines. Synthetic students follow a clean curriculum
path, so treat these numbers as a pipeline check and re-run on real data.

## Notes for your report
- Admin accounts are never self-registered; seed one or create it in a shell.
- CSRF protection is on for every form; passwords are hashed with Werkzeug.
- After adding materials in the admin panel, use Retrain model so the LSTM knows them (the ranker still scores new materials from the other signals meanwhile).
