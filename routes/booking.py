import io, hmac, hashlib
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_file, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import Package, Booking, Payment
booking_bp = Blueprint("booking", __name__)

@booking_bp.route("/package/<int:package_id>", methods=["GET","POST"])
@login_required
def book(package_id):
    package=Package.query.filter_by(id=package_id,active=True).first_or_404()
    if request.method=="POST":
        try:
            date=request.form["travel_date"]; travellers=int(request.form["travellers"])
            if not date or travellers < 1 or travellers > 20: raise ValueError()
        except (ValueError,KeyError):
            flash("Enter a valid date and traveller count.", "danger")
            return render_template("book.html", package=package)
        booking=Booking(user_id=current_user.id,package_id=package.id,travel_date=date,travellers=travellers,total_amount=package.price*travellers,status="Pending payment")
        db.session.add(booking); db.session.commit()
        return redirect(url_for("booking.pay",booking_id=booking.id))
    return render_template("book.html",package=package)

@booking_bp.route("/<int:booking_id>/pay", methods=["GET","POST"])
@login_required
def pay(booking_id):
    booking=Booking.query.filter_by(id=booking_id,user_id=current_user.id).first_or_404()
    if booking.status=="Confirmed": return redirect(url_for("main.dashboard"))
    key=current_app.config["RAZORPAY_KEY_ID"]; secret=current_app.config["RAZORPAY_KEY_SECRET"]
    if request.method=="POST":
        if not key or not secret:
            flash("Payments are disabled: configure Razorpay TEST keys in .env. No payment was taken.", "warning")
            return render_template("payment.html",booking=booking,key="")
        try:
            import razorpay
            client=razorpay.Client(auth=(key,secret))
            order=client.order.create({"amount":int(booking.total_amount*100),"currency":"INR","receipt":f"trip-{booking.id}"})
            payment=Payment(booking_id=booking.id,gateway_order_id=order["id"],amount=booking.total_amount,status="Created")
            db.session.add(payment); db.session.commit()
            return render_template("payment.html",booking=booking,key=key,order=order)
        except Exception:
            current_app.logger.exception("Razorpay order creation failed")
            flash("Could not create a payment order. Check Razorpay TEST credentials.", "danger")
    return render_template("payment.html",booking=booking,key=key)

@booking_bp.route("/payment/verify", methods=["POST"])
@login_required
def verify_payment():
    payload=request.get_json(silent=True) or {}
    booking=Booking.query.filter_by(id=payload.get("booking_id"),user_id=current_user.id).first_or_404()
    payment=Payment.query.filter_by(booking_id=booking.id,gateway_order_id=payload.get("razorpay_order_id")).first()
    secret=current_app.config["RAZORPAY_KEY_SECRET"]
    if not payment or not secret: return jsonify(success=False,message="Payment record or gateway configuration missing."),400
    body=f'{payload.get("razorpay_order_id")}|{payload.get("razorpay_payment_id")}'
    expected=hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected,str(payload.get("razorpay_signature",""))):
        payment.status="Verification failed"; db.session.commit()
        return jsonify(success=False,message="Payment signature verification failed."),400
    payment.gateway_payment_id=payload["razorpay_payment_id"]; payment.status="Paid"
    booking.status="Confirmed"; db.session.commit()
    return jsonify(success=True,redirect=url_for("main.dashboard"))

@booking_bp.route("/<int:booking_id>/cancel",methods=["POST"])
@login_required
def cancel(booking_id):
    booking=Booking.query.filter_by(id=booking_id,user_id=current_user.id).first_or_404()
    if booking.status in ["Confirmed","Cancelled"]:
        flash("Confirmed bookings require admin/refund review; contact support. Already-cancelled bookings cannot be changed.", "warning")
    else:
        booking.status="Cancelled"; db.session.commit(); flash("Booking cancelled.", "success")
    return redirect(url_for("main.dashboard"))

@booking_bp.route("/<int:booking_id>/invoice")
@login_required
def invoice(booking_id):
    booking=Booking.query.filter_by(id=booking_id,user_id=current_user.id).first_or_404()
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    output=io.BytesIO(); pdf=canvas.Canvas(output,pagesize=A4)
    pdf.setFont("Helvetica-Bold",20); pdf.drawString(60,790,"TripSense - Booking Invoice")
    pdf.setFont("Helvetica",11)
    lines=[f"Booking ID: {booking.id}",f"Package: {booking.package.title}",f"Destination: {booking.package.destination}",f"Travel date: {booking.travel_date}",f"Travellers: {booking.travellers}",f"Total: INR {booking.total_amount:,.2f}",f"Status: {booking.status}",f"Customer: {current_user.name}"]
    y=740
    for line in lines: pdf.drawString(60,y,line); y-=28
    pdf.drawString(60,y-20,"This invoice reflects the current booking record.")
    pdf.save(); output.seek(0)
    return send_file(output,as_attachment=True,download_name=f"TripSense-invoice-{booking.id}.pdf",mimetype="application/pdf")
