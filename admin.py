from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from extensions import db, bcrypt
from models import User, Assignment
from decorators import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/users")
@login_required
@role_required("ADMIN")
def users():
    filter_role = request.args.get("role", "ALL")
    sort = request.args.get("sort", "name_asc")

    query = User.query
    if filter_role and filter_role in ["ADMIN", "MANAGER", "DEVELOPER"]:
        query = query.filter_by(role=filter_role)

    if sort == "name_desc":
        query = query.order_by(User.name.desc())
    elif sort == "created_desc":
        query = query.order_by(User.id.desc())  # proxy for created_at
    elif sort == "created_asc":
        query = query.order_by(User.id.asc())   # proxy for created_at
    else:
        query = query.order_by(User.name.asc())

    users = query.all()
    managers = User.query.filter_by(role="MANAGER").all()
    developers = User.query.filter_by(role="DEVELOPER").all()
    assignments = Assignment.query.all()

    manager_lookup = {m.id: m for m in managers}
    developer_lookup = {d.id: d for d in developers}

    # Developers that are not currently assigned to any manager
    assigned_dev_ids = {a.developer_id for a in assignments}
    available_developers = [d for d in developers if d.id not in assigned_dev_ids]

    return render_template(
        "admin_users.html",
        users=users,
        managers=managers,
        developers=developers,
        assignments=assignments,
        manager_lookup=manager_lookup,
        developer_lookup=developer_lookup,
        filter_role=filter_role,
        sort=sort,
        available_developers=available_developers,
    )

@admin_bp.route("/create-user", methods=["POST"])
@login_required
@role_required("ADMIN")
def create_user():
    password = bcrypt.generate_password_hash(
        request.form["password"]
    ).decode("utf-8")

    role = request.form["role"]
    role_specialization = request.form.get("role_specialization")

    user = User(
        name=request.form["name"],
        email=request.form["email"],
        password_hash=password,
        role=role,
        role_specialization=role_specialization,
    )
    db.session.add(user)
    db.session.commit()

    # Optionally assign an initial developer when creating a manager
    initial_dev_id = request.form.get("initial_developer_id") or None
    if role == "MANAGER" and initial_dev_id:
        developer = User.query.get(initial_dev_id)
        if developer and developer.role == "DEVELOPER":
            existing_for_developer = Assignment.query.filter_by(developer_id=initial_dev_id).first()
            if not existing_for_developer:
                assignment = Assignment(manager_id=user.id, developer_id=initial_dev_id)
                db.session.add(assignment)
                db.session.commit()
    return redirect(url_for("admin.users"))

@admin_bp.route("/assign", methods=["POST"])
@login_required
@role_required("ADMIN")
def assign():
    manager_id = request.form["manager_id"]
    developer_id = request.form["developer_id"]

    manager = User.query.get(manager_id)
    developer = User.query.get(developer_id)

    # Validate manager exists and has MANAGER role
    if not manager or manager.role != "MANAGER":
        flash("Selected manager is invalid.")
        return redirect(url_for("admin.users"))

    # Validate developer exists and has DEVELOPER role
    if not developer or developer.role != "DEVELOPER":
        flash("Selected developer is invalid.")
        return redirect(url_for("admin.users"))

    # Ensure a developer can only be assigned to one manager at a time
    existing_for_developer = Assignment.query.filter_by(developer_id=developer_id).first()
    if existing_for_developer:
        flash("This developer is already assigned to a manager. Unassign them first before reassigning.")
        return redirect(url_for("admin.users"))

    assignment = Assignment(manager_id=manager_id, developer_id=developer_id)
    db.session.add(assignment)
    db.session.commit()
    flash("Developer assigned to manager successfully.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/unassign/<assignment_id>", methods=["POST"])
@login_required
@role_required("ADMIN")
def unassign(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    db.session.delete(assignment)
    db.session.commit()
    flash("Assignment removed successfully.", "success")
    return redirect(url_for("admin.users"))
