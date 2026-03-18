# ============================================
# Community Announcements API
# ============================================

from datetime import datetime
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity
)

app = Flask(__name__)
app.url_map.strict_slashes = False

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///announcements.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "secret-key"

db = SQLAlchemy(app)
ma = Marshmallow(app)
jwt = JWTManager(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Community Announcements API is running",
        "endpoints": {
            "register": "/register",
            "login": "/login",
            "announcements": "/announcements",
            "announcement_by_id": "/announcements/<id>",
            "health": "/health",
        }
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


def current_user_id():
    return int(get_jwt_identity())


@jwt.unauthorized_loader
def handle_missing_token(error_message):
    return jsonify({
        "message": "Missing or invalid Authorization header",
        "details": error_message,
    }), 401

# ---------------- Models ----------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    neighborhood = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

# ---------------- Schema ----------------

class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True


class AnnouncementSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Announcement
        load_instance = True


user_schema = UserSchema()

announcement_schema = AnnouncementSchema()
announcements_schema = AnnouncementSchema(many=True)

# ---------------- Auth ----------------

@app.route("/register", methods=["POST"])
def register():
    data = request.json

    user = User(
        username=data["username"],
        password=data["password"]
    )

    db.session.add(user)
    db.session.commit()

    return user_schema.jsonify(user)


@app.route("/login", methods=["POST"])
def login():
    data = request.json

    user = User.query.filter_by(
        username=data["username"],
        password=data["password"]
    ).first()

    if not user:
        return jsonify({"message": "Invalid credentials"}), 401

    # token = create_access_token(identity=user.id)
    token = create_access_token(identity=str(user.id))
    return jsonify(access_token=token)

# ---------------- Create Announcement ----------------

@app.route("/announcements", methods=["POST"])
@jwt_required()
def create_announcement():
    user_id = current_user_id()
    data = request.json

    announcement = Announcement(
        title=data["title"],
        message=data["message"],
        neighborhood=data["neighborhood"],
        user_id=user_id
    )

    db.session.add(announcement)
    db.session.commit()

    return announcement_schema.jsonify(announcement)

# ---------------- Get All ----------------

@app.route("/announcements", methods=["GET"])
def get_announcements():
    neighborhood = request.args.get("neighborhood")

    query = Announcement.query

    if neighborhood:
        query = query.filter_by(neighborhood=neighborhood)

    data = query.order_by(Announcement.created_at.desc()).all()

    return announcements_schema.jsonify(data)

# ---------------- Get Single ----------------

@app.route("/announcements/<int:id>", methods=["GET"])
def get_announcement(id):
    data = Announcement.query.get_or_404(id)
    return announcement_schema.jsonify(data)

# ---------------- Update ----------------

@app.route("/announcements/<int:id>", methods=["PUT"])
@jwt_required()
def update_announcement(id):
    user_id = current_user_id()
    announcement = Announcement.query.get_or_404(id)

    if announcement.user_id != user_id:
        return jsonify({"message": "Unauthorized"}), 403

    data = request.json

    announcement.title = data["title"]
    announcement.message = data["message"]
    announcement.neighborhood = data["neighborhood"]

    db.session.commit()

    return announcement_schema.jsonify(announcement)

# ---------------- Delete ----------------

@app.route("/announcements/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_announcement(id):
    user_id = current_user_id()
    announcement = Announcement.query.get_or_404(id)

    if announcement.user_id != user_id:
        return jsonify({"message": "Unauthorized"}), 403

    db.session.delete(announcement)
    db.session.commit()

    return jsonify({"message": "Deleted"})


@app.errorhandler(404)
def not_found(_error):
    return jsonify({
        "message": "Route not found",
        "available_routes": [
            "GET /",
            "GET /health",
            "POST /register",
            "POST /login",
            "GET /announcements",
            "POST /announcements",
            "GET /announcements/<id>",
            "PUT /announcements/<id>",
            "DELETE /announcements/<id>",
        ]
    }), 404

# ---------------- Init ----------------

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
