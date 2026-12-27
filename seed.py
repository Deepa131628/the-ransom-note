from db import get_connection

# (title, description, ransom_note, expected_severity)
SCENARIOS = [
    (
        "The Suspicious Invoice",
        "An employee opened an email attachment and a ransom note appeared.",
        "Your files are locked! Pay 2 Bitcoin within 48 hours or the key "
        "will be deleted. Do not contact the police.",
        "High",
    ),
    (
        "The Silent Server",
        "Shared files became unavailable and the system raised unusual alerts.",
        "All your company data is encrypted and copied. Pay within 24 hours "
        "or we publish it. Do not restart your servers.",
        "Critical",
    ),
    (
        "The Backup Trap",
        "A few files on one computer were locked. The backups must be checked.",
        "Some of your documents are locked. Contact us for the price. "
        "Your backups will not help you.",
        "Medium",
    ),
]

conn = get_connection()
cursor = conn.cursor()

added = 0
for scenario in SCENARIOS:
    # Skip if already added, so running twice makes no duplicates
    cursor.execute("SELECT id FROM scenarios WHERE title = %s", (scenario[0],))
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO scenarios "
            "(title, description, ransom_note, expected_severity) "
            "VALUES (%s, %s, %s, %s)",
            scenario,
        )
        added += 1

conn.commit()
cursor.close()
conn.close()
print(f"Done. {added} scenarios added.")