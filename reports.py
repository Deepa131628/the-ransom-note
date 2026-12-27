from io import BytesIO
from xml.sax.saxutils import escape
from flask import Blueprint, redirect, url_for, session, send_file
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from db import get_connection
from response import ACTIONS

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/report")
def report():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT i.id, i.scenario_id, i.chosen_severity, i.score, s.title, s.expected_severity "
            "FROM incidents i JOIN scenarios s ON s.id=i.scenario_id "
            "WHERE i.id=%s AND i.user_id=%s", (session.get("incident_id"), session["user_id"]))
        inc = cursor.fetchone()
        if inc is None:
            return redirect(url_for("auth.dashboard"))
        cursor.execute("SELECT type, details FROM evidence WHERE scenario_id=%s ORDER BY id",
                       (inc["scenario_id"],))
        evidence = cursor.fetchall()
        cursor.execute("SELECT choice_key, is_correct FROM decisions WHERE incident_id=%s ORDER BY id",
                       (inc["id"],))
        decisions = cursor.fetchall()
        cursor.execute(
            "SELECT f.filename, r.restored_hash, r.verified FROM file_hashes f "
            "LEFT JOIN recovery_records r ON r.file_hash_id=f.id AND r.incident_id=%s "
            "WHERE f.scenario_id=%s ORDER BY f.id", (inc["id"], inc["scenario_id"]))
        files = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    styles = getSampleStyleSheet()
    story = []

    def add(text, style="BodyText"):
        story.append(Paragraph(escape(str(text)), styles[style]))

    add("The Ransom Note - Incident Report", "Title")
    add("Simulation only. All data is fictional.")
    add("Scenario: " + inc["title"], "Heading2")
    add("Your severity: %s | Expected: %s" % (inc["chosen_severity"], inc["expected_severity"]))
    add("Response score: %s / 100" % ("-" if inc["score"] is None else inc["score"]))
    add("Evidence", "Heading2")
    for e in evidence:
        add("%s: %s" % (e["type"].upper(), e["details"]))
    add("Your decisions", "Heading2")
    for d in decisions:
        label = ACTIONS.get(d["choice_key"], (d["choice_key"],))[0]
        add("%s - %s" % (label, "Recommended" if d["is_correct"] else "Not recommended"))
    add("File verification (SHA-256)", "Heading2")
    for f in files:
        if not f["restored_hash"]:
            status = "Not checked"
        else:
            status = "Verified" if f["verified"] else "FAILED: hash does not match"
        add("%s: %s" % (f["filename"], status))
    story.append(Spacer(1, 12))

    buffer = BytesIO()
    SimpleDocTemplate(buffer).build(story)
    buffer.seek(0)
    return send_file(buffer, mimetype="application/pdf", as_attachment=True,
                     download_name="incident_report.pdf")
