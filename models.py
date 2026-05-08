from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    gender = db.Column(db.Enum('male', 'female'), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    records = db.relationship('BloodRecord', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class BloodRecord(db.Model):
    __tablename__ = 'blood_records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    identity_code = db.Column(db.String(32), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user_name = db.Column(db.String(50), nullable=True)
    user_gender = db.Column(db.String(10), nullable=True)
    user_age = db.Column(db.Integer, nullable=True)

    rbc = db.Column(db.Float, nullable=False)  # 红细胞
    wbc = db.Column(db.Float, nullable=False)  # 白细胞
    plt = db.Column(db.Float, nullable=False)  # 血小板
    glu = db.Column(db.Float, nullable=False)  # 血糖
    bl = db.Column(db.Float, nullable=False)   # 血脂

    is_abnormal = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'identity_code': self.identity_code,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'user_gender': self.user_gender,
            'user_age': self.user_age,
            'rbc': self.rbc,
            'wbc': self.wbc,
            'plt': self.plt,
            'glu': self.glu,
            'bl': self.bl,
            'is_abnormal': self.is_abnormal,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
