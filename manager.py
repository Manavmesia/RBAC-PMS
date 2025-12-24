from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Assignment, User
from decorators import role_required

manager_bp = Blueprint("manager", __name__, url_prefix="/manager")

@manager_bp.route("/developers")
@login_required
@role_required("ADMIN", "MANAGER")
def developers():
    if current_user.role == "ADMIN":
        assignments = Assignment.query.all()
    else:
        assignments = Assignment.query.filter_by(
            manager_id=current_user.id
        ).all()

    dev_ids = [a.developer_id for a in assignments]
    developers = User.query.filter(User.id.in_(dev_ids)).all()

    return render_template("dashboard.html", developers=developers)
