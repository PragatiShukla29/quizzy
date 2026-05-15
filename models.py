from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    scores = db.relationship('Score', backref='user', lazy=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(500), nullable=False)
    option_a = db.Column(db.String(200), nullable=False)
    option_b = db.Column(db.String(200), nullable=False)
    option_c = db.Column(db.String(200), nullable=False)
    option_d = db.Column(db.String(200), nullable=False)
    correct_option = db.Column(db.String(1), nullable=False) # 'A', 'B', 'C', or 'D'
    category = db.Column(db.String(100), nullable=False, default='Mixed') # e.g., 'Aptitude', 'Programming', 'Mixed'
    difficulty = db.Column(db.String(50), nullable=False, default='Medium') # 'Easy', 'Medium', 'Hard'

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False, default='Mixed')
    difficulty = db.Column(db.String(50), nullable=False, default='Medium')
    
    # Detailed metrics
    correct_count = db.Column(db.Integer, nullable=False, default=0)
    wrong_count = db.Column(db.Integer, nullable=False, default=0)
    skipped_count = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False)
    
    # Final calculated score (can be float due to negative marking)
    score = db.Column(db.Float, nullable=False)
    accuracy = db.Column(db.Float, nullable=False, default=0.0)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
