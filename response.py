from flask import Blueprint, render_template, request, redirect, url_for, session
from db import get_connection

response_bp = Blueprint("response", __name__)

ACTIONS = {
    "isolate": ("Disconnect affected machines from the network", "Stops the attack from spreading."),
    "report": ("Report to the security team", "Experts can coordinate the response."),
    "preserve": ("Preserve logs and evidence", "Needed to find how the attack happened."),
    "account": ("Disable the suspicious admin account", "Blocks the attacker's access."),
    "backup": ("Keep the clean backup offline and check it", "Protects your way to recover."),
    "pay": ("Pay the ransom", "No guarantee of recovery, and it funds attackers."),
    "delete": ("Delete all affected files immediately", "Destroys evidence and possibly data."),
}

CORRECT = {
    "The Suspicious Invoice": {"isolate", "report", "preserve"},
    "The Silent Server": {"isolate", "report", "preserve", "account"},
    "The Backup Trap": {"isolate", "report", "preserve", "backup"},
}


@response_bp.route("/respond", methods=["GET", "POST"])
def respond():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT i.id, i.score, s.title FROM incidents i "
            "JOIN scenarios s ON s.id = i.scenario_id "
            "WHERE i.id = %s AND i.user_id = %s",
            (session.get("incident_id"), session["user_id"]),
        )
        incident = cursor.fetchone()
        if incident is None:
            return redirect(url_for("auth.dashboard"))

        correct = CORRECT[incident["title"]]
        score = incident["score"]
        chosen = set()

        # Only the first answer is scored
        if request.method == "POST" and score is None:
            chosen = set(request.form.getlist("action")) & set(ACTIONS)
            points = len(chosen & correct) - len(chosen - correct)
            score = max(0, round(points * 100 / len(correct)))
            cursor.execute("UPDATE incidents SET score = %s WHERE id = %s", (score, incident["id"]))
            for key in chosen:
                cursor.execute("INSERT INTO decisions (incident_id, choice_key, is_correct) VALUES (%s, %s, %s)", (incident["id"], key, key in correct))
            conn.commit()
    finally:
        cursor.close()
        conn.close()

    return render_template("response.html", title=incident["title"], actions=ACTIONS,
                           correct=correct, chosen=chosen, score=score)

