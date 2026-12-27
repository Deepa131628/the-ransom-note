# The Ransom Note
**Ransomware Incident Response and Recovery Simulator**

A web-based cybersecurity training application to practise responding to ransomware incidents in a safe environment. It uses fictional incident data and harmless sample files.

## Project Workflow
Login → Dashboard → Select Scenario → Analyze Ransom Note → Investigate and Rate Severity → Respond → Restore → SHA-256 Verification → Generate PDF Report

## Key Features
- **Incident Simulation:** Practise handling fictional ransomware scenarios.
- **Ransom Note Analysis:** Examine simulated ransom notes.
- **Incident Investigation:** Investigate evidence and assess severity.
- **Incident Response:** Perform simulated response actions.
- **File Restoration:** Restore harmless sample files.
- **Integrity Verification:** Verify restored files using SHA-256 hashes.
- **PDF Report Generation:** Generate incident response and recovery reports.

## Technology Stack
- **Backend:** Python, Flask
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **PDF Generation:** ReportLab
- **Hashing:** SHA-256

## Installation and Setup

### 1. Clone the repository
```
git clone https://github.com/Deepa131628/the-ransom-note.git
cd the-ransom-note
```

### 2. Create and activate a virtual environment
```
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```
pip install -r requirements.txt
```

### 4. Set up the database
Open MySQL Workbench and run `schema.sql`.

### 5. Configure environment variables
Create a `.env` file in the project folder:
```
DB_PASSWORD=your_mysql_password
SECRET_KEY=your_long_random_secret_key
```

### 6. Insert sample data
```
python seed.py
python seed_evidence.py
python seed_files.py
```

### 7. Start the application
```
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## Project Objective
To provide a safe, interactive environment for learning ransomware incident response, digital investigation, file recovery and data integrity verification.

## Safety Disclaimer
This project is for educational and cybersecurity awareness purposes only. It does not perform real ransomware encryption, deploy malware or affect real user files or systems.
