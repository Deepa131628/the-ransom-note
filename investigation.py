from flask import Blueprint, render_template, request, redirect, url_for, session, abort, flash
from db import get_connection

investigation_bp = Blueprint("investigation", __name__)
LEVELS = ["Low", "Medium", "High", "Critical"]


@investigation_bp.route("/investigate/<int:scenario_id>", methods=["GET", "POST"])
def investigate(scenario_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, title, expected_severity FROM scenarios WHERE id = %s", (scenario_id,))
        scenario = cursor.fetchone()
        if scenario is None:
            abort(404)

        if request.method == "POST":
            chosen = request.form.get("severity")
            if chosen not in LEVELS:
                abort(400)
            cursor.execute(
                "INSERT INTO incidents (user_id, scenario_id, chosen_severity, status) "
                "VALUES (%s, %s, %s, 'Responding')",
                (session["user_id"], scenario_id, chosen),
            )
            conn.commit()
            session["incident_id"] = cursor.lastrowid
            if chosen == scenario["expected_severity"]:
                flash("Correct severity!")
            else:
                flash("Saved. Expected severity: " + scenario["expected_severity"])
            return redirect(url_for("investigation.investigate", scenario_id=scenario_id))

        cursor.execute("SELECT type, details FROM evidence WHERE scenario_id = %s ORDER BY id", (scenario_id,))
        evidence = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return render_template("investigation.html", scenario=scenario, evidence=evidence, levels=LEVELS)
