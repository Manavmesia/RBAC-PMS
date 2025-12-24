from extensions import db
from flask_login import UserMixin
import uuid

class User(UserMixin, db.Model):
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    role_specialization = db.Column(db.String(50))

class Assignment(db.Model):
    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    manager_id = db.Column(db.String, db.ForeignKey("user.id"), nullable=False)
    developer_id = db.Column(db.String, db.ForeignKey("user.id"), nullable=False)

    __table_args__ = (
        db.UniqueConstraint("manager_id", "developer_id"),
    )
