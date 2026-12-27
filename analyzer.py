import re
from flask import Blueprint, render_template, redirect, url_for, session, abort
from db import get_connection

analyzer_bp = Blueprint("analyzer", __name__)

# Warning sign -> words to look for
INDICATORS = {
    "Payment demand": r"\b(pay|bitcoin|price|crypto)\b",
    "Time pressure": r"\b(hours?|deadline|immediately|urgent)\b",
    "Encryption claim": r"\b(encrypted|locked)\b",
    "Data leak threat": r"\b(publish|leak|copied|sell)\b",
    "Isolation warning": r"\b(police|do not contact|do not restart)\b",
    "Backup threat": r"\bbackups?\b",
}


def analyze_note(text):
    return [
        name for name, pattern in INDICATORS.items()
        if re.search(pattern, text, re.IGNORECASE)
    ]


@analyzer_bp.route("/scenario/<int:scenario_id>")
def scenario(scenario_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, title, ransom_note FROM scenarios WHERE id = %s",
        (scenario_id,),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if row is None:
        abort(404)

    return render_template(
        "analyze.html", scenario=row, found=analyze_note(row["ransom_note"])
    )