import hashlib
from pathlib import Path
from db import get_connection

FILES = {"report.txt": b"Quarterly report: sample data only.\n",
         "staff.txt": b"Staff list: fictional names only.\n"}

conn = get_connection()
cursor = conn.cursor()
cursor.execute("SELECT id FROM scenarios")
for (sid,) in cursor.fetchall():
    folder = Path("sample_files/backup") / str(sid)
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in FILES.items():
        # report.txt backup is tampered on purpose
        (folder / name).write_bytes(data + b"CHANGED\n" if name == "report.txt" else data)
        cursor.execute("SELECT id FROM file_hashes WHERE scenario_id=%s AND filename=%s", (sid, name))
        if not cursor.fetchall():
            cursor.execute("INSERT INTO file_hashes (scenario_id, filename, original_hash) VALUES (%s,%s,%s)",
                           (sid, name, hashlib.sha256(data).hexdigest()))
conn.commit()
conn.close()
print("Sample files ready")
