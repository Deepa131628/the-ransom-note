import hashlib
import shutil
from pathlib import Path
from flask import Blueprint, render_template, request, redirect, url_for, session
from db import get_connection

recovery_bp = Blueprint("recovery", __name__)
BASE = Path(__file__).parent / "sample_files"


@recovery_bp.route("/recover", methods=["GET", "POST"])
def recover():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, scenario_id, score FROM incidents WHERE id=%s AND user_id=%s",
                       (session.get("incident_id"), session["user_id"]))
        incident = cursor.fetchone()
        if incident is None or incident["score"] is None:
            return redirect(url_for("auth.dashboard"))

        query = ("SELECT f.id, f.filename, f.original_hash, r.restored_at, r.restored_hash, r.verified "
                 "FROM file_hashes f LEFT JOIN recovery_records r "
                 "ON r.file_hash_id=f.id AND r.incident_id=%s WHERE f.scenario_id=%s ORDER BY f.id")
        params = (incident["id"], incident["scenario_id"])

        if request.method == "POST":
            cursor.execute(query, params)
            target = BASE / "restored" / str(incident["id"])
            target.mkdir(parents=True, exist_ok=True)
            for f in cursor.fetchall():
                if request.form.get("step") == "restore":
                    shutil.copyfile(BASE / "backup" / str(incident["scenario_id"]) / f["filename"],
                                    target / f["filename"])
                    cursor.execute(
                        "INSERT INTO recovery_records (incident_id, file_hash_id, restored_at) "
                        "VALUES (%s,%s,NOW()) ON DUPLICATE KEY UPDATE "
                        "restored_at=NOW(), restored_hash=NULL, verified=0",
                        (incident["id"], f["id"]))
                elif f["restored_at"]:
                    digest = hashlib.sha256((target / f["filename"]).read_bytes()).hexdigest()
                    cursor.execute(
                        "UPDATE recovery_records SET restored_hash=%s, verified=%s, checked_at=NOW() "
                        "WHERE incident_id=%s AND file_hash_id=%s",
                        (digest, digest == f["original_hash"], incident["id"], f["id"]))
            conn.commit()
            return redirect(url_for("recovery.recover"))

        cursor.execute(query, params)
        files = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    return render_template("recovery.html", files=files)
