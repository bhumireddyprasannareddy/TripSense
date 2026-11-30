from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from extensions import db
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email, password = request.form.get("name","").strip(), request.form.get("email","").lower().strip(), request.form.get("password","")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password with at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "warning")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            if email == current_app.config.get("ADMIN_EMAIL") and current_app.config.get("ADMIN_EMAIL"):
                user.role = "admin"
            db.session.add(user); db.session.commit()
            login_user(user); flash("Welcome to TripSense!", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form.get("email","").lower().strip()).first()
        if user and user.check_password(request.form.get("password","")):
            login_user(user); return redirect(url_for("admin.dashboard" if user.role == "admin" else "main.dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user(); flash("You have logged out.", "info")
    return redirect(url_for("main.index"))

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        flash("For this starter project, password recovery is not enabled. Configure a verified email delivery provider before enabling reset links.", "warning")
    return render_template("forgot_password.html")
