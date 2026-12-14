import os
from app import create_app
from app.extensions import db
from app.utils.seed_data import run_seed_if_needed
from sqlalchemy import inspect, text

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Lightweight SQLite migration for existing prototype databases.
        columns = {column["name"] for column in inspect(db.engine).get_columns("organisation")}
        if "acquisition_date" not in columns:
            with db.engine.begin() as connection:
                connection.execute(text("ALTER TABLE organisation ADD COLUMN acquisition_date DATE"))
        run_seed_if_needed()
    app.run(debug=True, host="0.0.0.0", port=5000)
