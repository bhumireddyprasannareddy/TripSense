from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from extensions import db
from models import User, Destination, Package, Booking, Payment
admin_bp=Blueprint("admin",__name__)

def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args,**kwargs):
        if current_user.role!="admin": abort(403)
        return fn(*args,**kwargs)
    return wrapper

@admin_bp.route("/")
@admin_required
def dashboard():
    return render_template("admin.html",users=User.query.count(),bookings=Booking.query.count(),destinations=Destination.query.count(),packages=Package.query.count(),revenue=sum(p.amount for p in Payment.query.filter_by(status="Paid").all()),recent=Booking.query.order_by(Booking.created_at.desc()).limit(8).all(),payments=Payment.query.order_by(Payment.created_at.desc()).limit(8).all())

@admin_bp.route("/users")
@admin_required
def users(): return render_template("admin_users.html",users=User.query.order_by(User.created_at.desc()).all())

@admin_bp.route("/destinations",methods=["GET","POST"])
@admin_required
def destinations():
    if request.method=="POST":
        db.session.add(Destination(name=request.form["name"],country=request.form.get("country","India"),description=request.form.get("description"),image_url=request.form.get("image_url"),best_time=request.form.get("best_time"))); db.session.commit(); flash("Destination added.","success")
    return render_template("admin_destinations.html",items=Destination.query.all())

@admin_bp.route("/destinations/<int:item_id>/delete",methods=["POST"])
@admin_required
def delete_destination(item_id):
    item=Destination.query.get_or_404(item_id)
    from models import SavedDestination
    SavedDestination.query.filter_by(destination_id=item.id).delete()
    db.session.delete(item); db.session.commit(); flash("Destination deleted.","success")
    return redirect(url_for("admin.destinations"))

@admin_bp.route("/packages",methods=["GET","POST"])
@admin_required
def packages():
    if request.method=="POST":
        try:
            item=Package(title=request.form["title"],destination=request.form["destination"],days=int(request.form["days"]),price=float(request.form["price"]),description=request.form.get("description"),image_url=request.form.get("image_url"))
            db.session.add(item); db.session.commit(); flash("Package added.","success")
        except (ValueError,KeyError): flash("Please enter valid package details.","danger")
    return render_template("admin_packages.html",items=Package.query.all())

@admin_bp.route("/packages/<int:item_id>/delete",methods=["POST"])
@admin_required
def delete_package(item_id):
    item=Package.query.get_or_404(item_id)
    if Booking.query.filter_by(package_id=item.id).first():
        item.active=False; flash("Package has bookings, so it was archived instead of deleted.","warning")
    else: db.session.delete(item); flash("Package deleted.","success")
    db.session.commit(); return redirect(url_for("admin.packages"))

@admin_bp.route("/bookings")
@admin_required
def bookings(): return render_template("admin_bookings.html",items=Booking.query.order_by(Booking.created_at.desc()).all())

@admin_bp.route("/bookings/<int:item_id>/status",methods=["POST"])
@admin_required
def update_booking(item_id):
    item=Booking.query.get_or_404(item_id); status=request.form.get("status")
    if status in ["Pending payment","Confirmed","Cancelled","Completed"]: item.status=status; db.session.commit(); flash("Booking status updated.","success")
    return redirect(url_for("admin.bookings"))
