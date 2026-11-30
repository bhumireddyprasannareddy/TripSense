from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Destination, Package, Booking, TravelPlan
from extensions import db
main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    q = request.args.get("q","").strip()
    destinations = Destination.query.filter(Destination.name.ilike(f"%{q}%")).all() if q else Destination.query.limit(6).all()
    packages = Package.query.filter_by(active=True).all()
    return render_template("index.html", destinations=destinations, packages=packages, q=q)

@main_bp.route("/explore")
def explore():
    q=request.args.get("q","").strip()
    destinations=Destination.query.filter(Destination.name.ilike(f"%{q}%")).all() if q else Destination.query.all()
    return render_template("explore.html", destinations=destinations)

@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", bookings=Booking.query.filter_by(user_id=current_user.id).order_by(Booking.created_at.desc()).all(), plans=TravelPlan.query.filter_by(user_id=current_user.id).order_by(TravelPlan.created_at.desc()).all())

@main_bp.route("/save-destination/<int:destination_id>", methods=["POST"])
@login_required
def save_destination(destination_id):
    from models import SavedDestination
    if not SavedDestination.query.filter_by(user_id=current_user.id,destination_id=destination_id).first():
        db.session.add(SavedDestination(user_id=current_user.id,destination_id=destination_id)); db.session.commit()
    flash("Destination saved to your wishlist.", "success")
    return redirect(request.referrer or url_for("main.explore"))

@main_bp.route("/about")
def about(): return render_template("about.html")
