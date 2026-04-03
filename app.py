import os
import re
from datetime import timedelta
from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

# ================= INIT =================
load_dotenv()
app = Flask(__name__)

# ================= CONFIG =================
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "secret")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "jwt-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///plotproof.db"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)

# ================= EXTENSIONS =================
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

limiter = Limiter(key_func=get_remote_address)
limiter.init_app(app)

# ================= MODEL =================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(128), unique=True)
    password_hash = db.Column(db.String(256))

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    @staticmethod
    def hash_password(password):
        return bcrypt.generate_password_hash(password).decode("utf-8")

# ================= DB INIT =================
with app.app_context():
    db.create_all()

# ================= VALIDATION =================
village_re = re.compile(r"^[a-zA-Z0-9\s\-']{2,120}$")
survey_re = re.compile(r"^[A-Za-z0-9\-\/]{1,60}$")

def valid_village(v):
    return isinstance(v, str) and village_re.fullmatch(v.strip())

def valid_survey(s):
    return isinstance(s, str) and survey_re.fullmatch(s.strip())

# ================= SECURITY =================
def is_malicious(input_text):
    if not input_text:
        return False

    patterns = [
        r"'", r"--", r";", r"\bOR\b", r"\bAND\b",
        r"\bSELECT\b", r"\bDROP\b", r"\bINSERT\b",
        r"\bDELETE\b", r"\bUPDATE\b"
    ]

    for pattern in patterns:
        if re.search(pattern, input_text, re.IGNORECASE):
            return True

    return False

user_requests = {}

# ================= ROUTES =================
@app.route("/")
def home():
    return render_template("index.html")

# ================= AUTH =================
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()

    try:
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"msg": "Missing fields"}), 200

        if User.query.filter_by(username=username).first():
            return jsonify({"msg": "User already exists"}), 200

        hashed_pw = User.hash_password(password)

        new_user = User(username=username, password_hash=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        return jsonify({"msg": "Registered successfully"}), 200

    except Exception as e:
        print("REGISTER ERROR:", str(e))
        return jsonify({"msg": "Server error"}), 200


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    try:
        user = User.query.filter_by(username=data.get("username")).first()

        if not user or not user.check_password(data.get("password")):
            return jsonify({"msg": "Invalid credentials"}), 200

        token = create_access_token(identity=str(user.id))

        return jsonify({"access_token": token}), 200

    except Exception as e:
        print("LOGIN ERROR:", str(e))
        return jsonify({"msg": "Server error"}), 200


# ================= AI SEARCH =================
@app.route("/api/land/search", methods=["POST"])
@jwt_required()
def secure_search():

    data = request.get_json()

    village = data.get("village", "")
    survey = data.get("survey_number", "")
    user_id = get_jwt_identity()

    print("🔍 Input:", village, survey)

    # 🚨 SECURITY FIRST (VERY IMPORTANT)
    if is_malicious(village) or is_malicious(survey):
        print("🚨 SQL Injection Attempt Detected!")

        return jsonify({
            "result": "Blocked",
            "reason": "⚠ Suspicious input detected (possible SQL Injection)",
            "owner": "-",
            "case_status": "-",
            "dispute_type": "-",
            "suggestions": [
                "Do not use special characters like ' or --",
                "Enter valid village and survey number",
                "Suspicious activity is being monitored"
            ],
            "alert": "🚨 SECURITY WARNING"
        }), 200

    # ✅ VALIDATION
    if not valid_village(village):
        return jsonify({"msg": "Invalid village"}), 200

    if not valid_survey(survey):
        return jsonify({"msg": "Invalid survey"}), 200

    # 🚨 RATE LIMIT
    user_requests[user_id] = user_requests.get(user_id, 0) + 1
    if user_requests[user_id] > 50:
        return jsonify({"msg": "⚠ Suspicious activity", "alert": True}), 200

    # ================= AI =================
    try:
        from ai_model import analyze_land
        result = analyze_land(village, survey)

    except Exception as e:
        print("🔥 AI ERROR:", str(e))

        return jsonify({
            "result": "Error",
            "confidence": "0%",
            "reason": str(e),
            "owner": "-",
            "case_status": "-",
            "suggestions": []
        }), 200

    print("✅ AI Result:", result)

    return jsonify({
        "result": result[0],
        "confidence": result[3],
        "reason": result[4],
        "owner": result[5],
        "case_status": result[6],
        "suggestions": result[12] if len(result) > 12 else []
    })


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)