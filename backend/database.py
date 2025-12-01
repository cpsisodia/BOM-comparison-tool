from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Comparison(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    master_file = db.Column(db.String(255), nullable=False)
    target_file = db.Column(db.String(255), nullable=False) # This will store a comma-separated list of target filenames
    comparison_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Comparison {self.id}>'
