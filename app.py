from flask import Flask, render_template, request, redirect, url_for, flash, Response
from database import init_db, add_lead, get_leads, get_lead, get_dashboard_stats, seed_demo_data
from model import predict_lead
from insights import make_recommendation
import csv
import io

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"

with app.app_context():
    init_db()
    seed_demo_data()

@app.route("/")
def dashboard():
    leads = get_leads(limit=8)
    stats = get_dashboard_stats()
    return render_template("dashboard.html", leads=leads, stats=stats)

@app.route("/leads")
def leads_page():
    leads = get_leads()
    return render_template("leads.html", leads=leads)

@app.route("/leads/new", methods=["GET", "POST"])
def new_lead():
    if request.method == "POST":
        try:
            lead = {
                "name": request.form["name"].strip(),
                "email": request.form["email"].strip(),
                "industry": request.form["industry"],
                "source": request.form["source"],
                "budget": float(request.form["budget"]),
                "interactions": int(request.form["interactions"]),
                "days_since_contact": int(request.form["days_since_contact"]),
                "pages_viewed": int(request.form["pages_viewed"]),
                "requested_callback": 1 if request.form.get("requested_callback") else 0,
            }
            if not lead["name"] or not lead["email"]:
                raise ValueError("Name and email are required.")
            prediction = predict_lead(lead)
            recommendation = make_recommendation(lead, prediction)
            add_lead(lead, prediction, recommendation)
            flash("Lead added and scored successfully.", "success")
            return redirect(url_for("leads_page"))
        except (ValueError, KeyError) as exc:
            flash(f"Please check your input: {exc}", "error")
    return render_template("new_lead.html")

@app.route("/leads/<int:lead_id>")
def lead_detail(lead_id):
    lead = get_lead(lead_id)
    if not lead:
        flash("Lead not found.", "error")
        return redirect(url_for("leads_page"))
    return render_template("lead_detail.html", lead=lead)

@app.route("/leads/export")
def export_leads():
    rows = get_leads()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Name", "Email", "Industry", "Source", "Budget",
                     "Interactions", "Days Since Contact", "Pages Viewed",
                     "Callback Requested", "Conversion Probability", "Lead Category",
                     "Recommendation", "Created At"])
    for r in rows:
        writer.writerow([r["id"], r["name"], r["email"], r["industry"], r["source"],
                         r["budget"], r["interactions"], r["days_since_contact"],
                         r["pages_viewed"], r["requested_callback"], r["probability"],
                         r["category"], r["recommendation"], r["created_at"]])
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=leads_export.csv"})

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
