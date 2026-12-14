from flask import Flask, render_template
from config import Config
from app.extensions import db, csrf


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    csrf.init_app(app)

    # Ensure all models are registered with SQLAlchemy's metadata
    with app.app_context():
        from app import models  # noqa: F401
        from sqlalchemy import inspect, text

        # Keep deployed SQLite databases in sync when the app is started by
        # Gunicorn (where run.py's __main__ block does not execute).
        db.create_all()
        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"):
            columns = {column["name"] for column in inspect(db.engine).get_columns("organisation")}
            if "acquisition_date" not in columns:
                with db.engine.begin() as connection:
                    connection.execute(text("ALTER TABLE organisation ADD COLUMN acquisition_date DATE"))

        from app.utils.seed_data import run_seed_if_needed
        run_seed_if_needed()

    # ---- Register blueprints ----
    from app.routes.dashboard import bp as dashboard_bp
    from app.routes.donors import bp as donors_bp
    from app.routes.organisations import bp as organisations_bp
    from app.routes.interactions import bp as interactions_bp
    from app.routes.campaigns import bp as campaigns_bp
    from app.routes.events import bp as events_bp
    from app.routes.followups import bp as followups_bp
    from app.routes.assistant import bp as assistant_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(donors_bp)
    app.register_blueprint(organisations_bp)
    app.register_blueprint(interactions_bp)
    app.register_blueprint(campaigns_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(followups_bp)
    app.register_blueprint(assistant_bp)

    # ---- Template helpers ----
    from app.utils.helpers import format_currency, format_date, time_ago
    app.jinja_env.filters["inr"] = format_currency
    app.jinja_env.filters["fdate"] = format_date
    app.jinja_env.filters["time_ago"] = time_ago

    # ---- Error handlers ----
    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("500.html"), 500

    return app
