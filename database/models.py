from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db

topic_prereq = db.Table(
    "topic_prereq",
    db.Column("topic_id", db.Integer, db.ForeignKey("topic.id"), primary_key=True),
    db.Column("prereq_id", db.Integer, db.ForeignKey("topic.id"), primary_key=True),
)

STATUSES = ("locked", "available", "in_progress", "completed", "needs_revision")
KINDS = ("video", "notes", "exercise", "quiz")


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="student")  # student | admin
    goal_topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"))
    diagnostic_done = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    goal = db.relationship("Topic", foreign_keys=[goal_topic_id])
    attempts = db.relationship("Attempt", backref="user", cascade="all, delete-orphan")
    activities = db.relationship("Activity", backref="user", cascade="all, delete-orphan")
    responses = db.relationship("QuestionResponse", backref="user", cascade="all, delete-orphan")
    roadmap = db.relationship("RoadmapItem", backref="user", cascade="all, delete-orphan",
                              order_by="RoadmapItem.position")

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

    @property
    def is_admin(self):
        return self.role == "admin"


class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(300), default="")
    difficulty = db.Column(db.Integer, default=1)      # 1 easy .. 3 hard
    position = db.Column(db.Integer, default=0)        # tie-breaker for roadmap ordering

    prereqs = db.relationship(
        "Topic", secondary=topic_prereq,
        primaryjoin=id == topic_prereq.c.topic_id,
        secondaryjoin=id == topic_prereq.c.prereq_id,
        backref="dependents")
    materials = db.relationship("Material", backref="topic", cascade="all, delete-orphan")
    questions = db.relationship("Question", backref="topic", cascade="all, delete-orphan")


class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    kind = db.Column(db.String(12), nullable=False)    # video | notes | exercise | quiz
    difficulty = db.Column(db.Integer, default=1)
    duration_min = db.Column(db.Integer, default=15)
    url = db.Column(db.String(300), default="")
    description = db.Column(db.String(400), default="")


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=False)
    text = db.Column(db.String(300), nullable=False)
    options = db.Column(db.JSON, nullable=False)       # list[str]
    answer = db.Column(db.Integer, nullable=False)     # index into options
    is_diagnostic = db.Column(db.Boolean, default=False)
    difficulty = db.Column(db.Integer, default=2)       # 1 easy .. 3 hard (used by adaptive quizzes)
    responses = db.relationship("QuestionResponse", backref="question", cascade="all, delete-orphan")


class Attempt(db.Model):
    """One quiz (or diagnostic section) attempt on one topic."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)        # percent
    correct = db.Column(db.Integer, default=0)
    total = db.Column(db.Integer, default=0)
    time_spent_sec = db.Column(db.Integer, default=0)
    attempt_no = db.Column(db.Integer, default=1)
    is_diagnostic = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    topic = db.relationship("Topic")


class QuestionResponse(db.Model):
    """Per-question result, so quizzes can re-serve questions a student got wrong."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    question_id = db.Column(db.Integer, db.ForeignKey("question.id"), nullable=False)
    correct = db.Column(db.Boolean, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)


class Activity(db.Model):
    """A completed learning material. Ordered per student, these rows are the LSTM's sequences."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    material_id = db.Column(db.Integer, db.ForeignKey("material.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=False)
    time_spent_min = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    material = db.relationship("Material")


class RoadmapItem(db.Model):
    __table_args__ = (db.UniqueConstraint("user_id", "topic_id"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=False)
    position = db.Column(db.Integer, default=0)
    status = db.Column(db.String(16), default="locked")
    reason = db.Column(db.String(200), default="")
    topic = db.relationship("Topic")
