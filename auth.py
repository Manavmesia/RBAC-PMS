import json
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, bcrypt
from models import User

# #region agent log
def _log(location, message, data=None, hypothesis_id=None):
    try:
        with open(r"c:\Users\manav\OneDrive\Desktop\TechVoot\Python Practice\Python Demo\.cursor\debug.log", "a", encoding="utf-8") as f:
            f.write(json.dumps({"sessionId":"debug-session","runId":"run1","hypothesisId":hypothesis_id,"location":location,"message":message,"data":data or {},"timestamp":int(datetime.now().timestamp()*1000)})+"\n")
    except: pass
# #endregion agent log

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/")
def roles():
    return render_template("roles.html")

@auth_bp.route("/login/<role>", methods=["GET", "POST"])
def login_role(role):
    # #region agent log
    _log("auth.py:15", "Role-specific login accessed", {"role":role,"method":request.method}, "A")
    # #endregion agent log
    role_upper = role.upper()
    if role_upper not in ["ADMIN", "MANAGER", "DEVELOPER"]:
        # #region agent log
        _log("auth.py:19", "Invalid role provided", {"role":role_upper}, "A")
        # #endregion agent log
        flash("Invalid role")
        return redirect(url_for("auth.roles"))
    
    if request.method == "POST":
        # #region agent log
        _log("auth.py:25", "Processing login POST", {"role":role_upper,"email":request.form.get("email","")}, "A")
        # #endregion agent log
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and bcrypt.check_password_hash(
            user.password_hash, request.form["password"]
        ):
            # Verify user has the correct role
            if user.role != role_upper:
                # #region agent log
                _log("auth.py:32", "Role mismatch", {"user_role":user.role,"requested_role":role_upper}, "B")
                # #endregion agent log
                flash(f"Invalid credentials for {role_upper} role")
                return render_template("login.html", role=role_upper, show_register=(role_upper == "ADMIN" and not User.query.filter_by(role="ADMIN").first()))
            # #region agent log
            _log("auth.py:36", "Login successful", {"user_role":user.role,"user_email":user.email}, "A")
            # #endregion agent log
            login_user(user)
            return redirect(url_for("auth.dashboard"))
        # #region agent log
        _log("auth.py:40", "Invalid credentials", {}, "B")
        # #endregion agent log
        flash("Invalid credentials")
    
    # Allow multiple admins: always show register link on admin login
    show_register = (role_upper == "ADMIN")
    # #region agent log
    _log("auth.py:45", "Rendering login page", {"role":role_upper,"show_register":show_register}, "A")
    # #endregion agent log
    return render_template("login.html", role=role_upper, show_register=show_register)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and bcrypt.check_password_hash(
            user.password_hash, request.form["password"]
        ):
            login_user(user)
            return redirect(url_for("auth.dashboard"))
        flash("Invalid credentials")
    return render_template("login.html")

@auth_bp.route("/register-admin", methods=["GET", "POST"])
def register_admin():
    # #region agent log
    _log("auth.py:50", "Register admin accessed", {"method":request.method}, "A")
    # #endregion agent log
    if request.method == "POST":
        # #region agent log
        _log("auth.py:59", "Processing admin registration POST", {"email":request.form.get("email","")}, "A")
        # #endregion agent log
        # Validate password confirmation
        if request.form["password"] != request.form["confirm_password"]:
            # #region agent log
            _log("auth.py:63", "Password confirmation mismatch", {}, "B")
            # #endregion agent log
            flash("Passwords do not match")
            return render_template("register_admin.html")
        
        # Check if email already exists
        if User.query.filter_by(email=request.form["email"]).first():
            # #region agent log
            _log("auth.py:70", "Email already exists", {"email":request.form.get("email","")}, "B")
            # #endregion agent log
            flash("Email already registered")
            return render_template("register_admin.html")
        
        password = bcrypt.generate_password_hash(
            request.form["password"]
        ).decode("utf-8")

        admin = User(
            name=request.form["name"],
            email=request.form["email"],
            password_hash=password,
            role="ADMIN"
        )
        db.session.add(admin)
        db.session.commit()
        # #region agent log
        _log("auth.py:87", "Admin registered successfully", {"email":request.form.get("email","")}, "A")
        # #endregion agent log
        flash("Admin registered successfully. Please login.", "success")
        return redirect(url_for("auth.login_role", role="admin"))

    # #region agent log
    _log("auth.py:92", "Rendering register admin form", {}, "A")
    # #endregion agent log
    return render_template("register_admin.html")

@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@auth_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        # Check if email is already taken by another user
        existing_user = User.query.filter_by(email=email).first()
        if existing_user and existing_user.id != current_user.id:
            flash("Email is already registered by another user.")
            return render_template("settings.html")

        # If password is provided, validate it
        if password:
            if bcrypt.check_password_hash(current_user.password_hash, password):
                flash("Cannot use your previous password.")
                return render_template("settings.html")
            if password != confirm_password:
                flash("Passwords do not match.")
                return render_template("settings.html")
            # Hash the new password
            password_hash = bcrypt.generate_password_hash(password).decode("utf-8")
            current_user.password_hash = password_hash

        # Update name and email
        current_user.name = name
        current_user.email = email

        db.session.commit()
        flash("Settings updated successfully.", "success")
        return redirect(url_for("auth.settings"))

    return render_template("settings.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.roles"))
