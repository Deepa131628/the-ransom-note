from db import get_connection

EVIDENCE = {
    "The Suspicious Invoice": [
        ("email", "Invoice.zip came from billing@vendor-pay.example, an unknown sender."),
        ("alert", "Antivirus warned about a script run from the attachment."),
        ("log", "Many files on one finance laptop were renamed within 5 minutes."),
    ],
    "The Silent Server": [
        ("alert", "High CPU and mass file changes on the shared file server."),
        ("log", "An admin account logged in at 2:13 AM from an unknown device."),
        ("log", "A large amount of data was sent to an outside address."),
    ],
    "The Backup Trap": [
        ("alert", "A few documents on one computer cannot be opened."),
        ("log", "No unusual activity was found on other computers."),
        ("backup", "Last night's backup is offline and has not been changed."),
    ],
}

conn = get_connection()
cursor = conn.cursor()
added = 0
for title, items in EVIDENCE.items():
    cursor.execute("SELECT id FROM scenarios WHERE title = %s", (title,))
    row = cursor.fetchone()
    if row is None:
        print("Scenario not found:", title)
        continue
    cursor.execute("SELECT COUNT(*) FROM evidence WHERE scenario_id = %s", (row[0],))
    if cursor.fetchone()[0] > 0:
        continue
    for kind, details in items:
        cursor.execute(
            "INSERT INTO evidence (scenario_id, type, details) VALUES (%s, %s, %s)",
            (row[0], kind, details),
        )
        added += 1
conn.commit()
cursor.close()
conn.close()
print(f"Done. {added} evidence records added.")
