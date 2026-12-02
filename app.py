import os

import click
from flask import Flask, redirect, url_for
from flask_login import current_user

from config import Config
from extensions import csrf, db, login_manager

STATUS_LABEL = {"locked": "Locked", "available": "Available", "in_progress": "In progress",
                "completed": "Completed", "needs_revision": "Needs revision"}


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["MODEL_DIR"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    from database.models import User
    from routes import admin, auth, student

    @login_manager.user_loader
    def load_user(uid):
        return db.session.get(User, int(uid))

    for bp in (auth.bp, student.bp, admin.bp):
        app.register_blueprint(bp)

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("admin.dashboard" if current_user.is_admin else "student.dashboard"))
        return redirect(url_for("auth.login"))

    app.jinja_env.globals["STATUS_LABEL"] = STATUS_LABEL  # global so imported macros can see it

    @app.template_filter("pct")
    def pct(v):
        return "–" if v is None else f"{v:.0f}%"

    @app.cli.command("seed")
    def seed_cmd():
        """Reset the database and load the sample curriculum + students."""
        from database.seed import seed_all
        db.drop_all(); db.create_all(); seed_all()
        click.echo("Database seeded.")

    @app.cli.command("train")
    def train_cmd():
        """Train the sequence (LSTM) model on stored activity."""
        from ml.train import train_and_save
        click.echo(train_and_save(app.config["MODEL_DIR"], app.config["SEQ_LEN"]))

    with app.app_context():
        db.create_all()
    return app


def bootstrap(app):
    """First run: seed sample data and train the model so the app works out of the box."""
    from database.models import User
    from database.seed import seed_all
    from ml.sequence_model import load_model
    from ml.train import train_and_save
    with app.app_context():
        if User.query.count() == 0:
            print("First run: seeding sample data ...")
            seed_all()
        if load_model(app.config["MODEL_DIR"]) is None:
            print("Training recommendation model (about a minute) ...")
            print(train_and_save(app.config["MODEL_DIR"], app.config["SEQ_LEN"]))


app = create_app()

if __name__ == "__main__":
    bootstrap(app)
    print("\nDemo logins:  student@demo.com / student123   |   admin@demo.com / admin123   |   newbie@demo.com / student123\n")
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5000)))
