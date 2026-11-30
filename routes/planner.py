import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from extensions import db
from models import TravelPlan
from services.ai_planner import generate_itinerary
planner_bp = Blueprint("planner", __name__)

@planner_bp.route("/", methods=["GET","POST"])
@login_required
def create():
    if request.method == "POST":
        data = {k: request.form.get(k,"").strip() for k in ["origin","destination","start_date","days","travellers","budget","preferences","transport","hotel","language"]}
        try:
            days, travellers, budget = int(data["days"]), int(data["travellers"]), float(data["budget"])
            if not data["origin"] or not data["destination"] or not (1 <= days <= 30) or not (1 <= travellers <= 20) or budget <= 0:
                raise ValueError()
        except ValueError:
            flash("Check your locations, dates, duration, traveller count and budget.", "danger")
            return render_template("planner.html", data=data)
        try:
            itinerary = generate_itinerary(data, current_app.config)
        except Exception as exc:
            current_app.logger.exception("AI planner error")
            flash(f"Planner could not generate a plan: {str(exc)[:180]}", "danger")
            return render_template("planner.html", data=data)
        plan=TravelPlan(user_id=current_user.id, origin=data["origin"], destination=data["destination"], start_date=data["start_date"], days=days, travellers=travellers, budget=budget, language=data["language"], itinerary=itinerary)
        db.session.add(plan); db.session.commit()
        return render_template("plan_result.html", plan=plan, itinerary=json.loads(itinerary))
    return render_template("planner.html", data={})

@planner_bp.route("/<int:plan_id>")
@login_required
def view_plan(plan_id):
    plan=TravelPlan.query.filter_by(id=plan_id,user_id=current_user.id).first_or_404()
    return render_template("plan_result.html", plan=plan, itinerary=json.loads(plan.itinerary))
