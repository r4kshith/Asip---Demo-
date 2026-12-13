import os
from app import create_app
from app.extensions import db
from app.utils.seed_data import run_seed_if_needed

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        run_seed_if_needed()
    app.run(debug=True, host="0.0.0.0", port=5000)
