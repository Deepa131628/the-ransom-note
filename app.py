from flask import Flask
from flask_wtf.csrf import CSRFProtect
from config import SECRET_KEY
from auth import auth_bp
from analyzer import analyzer_bp
from investigation import investigation_bp
from response import response_bp
from recovery import recovery_bp
from reports import reports_bp
app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY

CSRFProtect(app)          # protects forms from fake requests
app.register_blueprint(auth_bp)   # adds the /register page
app.register_blueprint(analyzer_bp)
app.register_blueprint(investigation_bp)
app.register_blueprint(response_bp)
app.register_blueprint(recovery_bp)
app.register_blueprint(reports_bp)

@app.route("/")
def home():
    return "The Ransom Note is running!"


if __name__ == "__main__":
    app.run(debug=True)  # local development only
