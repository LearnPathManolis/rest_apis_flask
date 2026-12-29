import base64
import hashlib
import hmac
import json
import re
import time
from pathlib import Path
from cryptography.exceptions import InvalidSignature, InvalidTag
from sqlalchemy.exc import IntegrityError
from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.middleware.proxy_fix import ProxyFix
from database import db, User, UserIntegration, users, visitors, Visits, WebhookEvent
from config import Config
import requests
from auth import require_api_key
from crypto import decrypt_token, email_lookup, encrypt_email, encrypt_token

# flask needs to know where the database folder is
PROJECT_ROOT = Path(__file__).resolve().parents[2]
app = Flask(
    __name__,
    instance_path=str(PROJECT_ROOT / "backend" / "instance"),
)

# nginx is the 1 proxy in front of flask, so trust only the ip and the
# http/https that nginx adds. without this every visitor looks like 127.0.0.1
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)


# all api routes share this versioned prefix
bp = Blueprint("api", __name__, url_prefix="/api/v1")

# connect flask to sqlite and bind db to THIS app
app.config.from_object(Config)

# only the addresses of my webpage are allowed to read the api from a browser
CORS(app, resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}})

db.init_app(app)

with app.app_context():
    db.create_all()


# only accept a webhook that was sent in the last 5 minutes
def fresh_timestamp(value):
    try:
        timestamp = int(value)
    except ValueError:
        return False
    return abs(int(time.time()) - timestamp) <= 300


# both webhook routes use this, after they check the signature
def save_event(body):
    try:
        event = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return jsonify({"error": "Invalid JSON"}), 400

    if not isinstance(event, dict):
        return jsonify({"error": "Event must be a JSON object"}), 400

    # the sender's id lets the database recognize a repeated event
    event_id = event.get("id")
    if not isinstance(event_id, str) or not event_id.strip():
        return jsonify({"error": "Event id is required"}), 400
    event_id = event_id.strip()

    db.session.add(WebhookEvent(event_id=event_id))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if db.session.get(WebhookEvent, event_id) is not None:
            # acknowledge repeats without printing the event again
            return jsonify({"ok": True, "duplicate": True}), 200
        raise

    print(event)
    return jsonify({"ok": True}), 200


@bp.post("/webhooks/payments")
def payment_webhook():
    body = request.get_data()
    timestamp_header = request.headers.get("X-Timestamp", "")
    signature = request.headers.get("X-Signature", "")

    if not fresh_timestamp(timestamp_header):
        return jsonify({"error": "Invalid timestamp or signature"}), 401

    signed_body = f"{timestamp_header}.".encode("utf-8") + body
    expected_signature = hmac.new(
        app.config["WEBHOOK_SECRET"].encode(),
        signed_body,
        hashlib.sha256,
    ).hexdigest()

    if not signature or not hmac.compare_digest(signature, expected_signature):
        return jsonify({"error": "Invalid timestamp or signature"}), 401

    return save_event(body)


# v2: the sender signs with a private key, and my app has only the public key.
# so my app can check a message but can't make a fake one
@bp.post("/webhooks/payments-v2")
def payment_webhook_v2():
    body = request.get_data()
    timestamp = request.headers.get("X-Timestamp", "")
    if not fresh_timestamp(timestamp):
        return jsonify({"error": "Invalid timestamp or signature"}), 401

    try:
        signature = base64.b64decode(request.headers.get("X-Signature", ""), validate=True)
        app.config["WEBHOOK_PUBLIC_KEY"].verify(signature, f"{timestamp}.".encode() + body)
    except (ValueError, InvalidSignature):   # not base64, or a wrong signature
        return jsonify({"error": "Invalid timestamp or signature"}), 401

    return save_event(body)


def valid_email(email):
    return isinstance(email, str) and "@" in email


# saves the user, returns False if another user already has this email
def save_user():
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        if "email_lookup" in str(error.orig):
            return False
        raise
    return True


#anything inside <> will be abel to retrieved and put isndie a method 
# as input

@bp.route("/users/<user_id>", methods=["PATCH","GET", "DELETE"])
@require_api_key
def edit_and_see_users(user_id):

    try:
        uid = int(user_id)
    except ValueError:
        return f"Invalid user id: {user_id}", 400

    user = db.session.get(User, uid)

    if user:

    #patch
        if request.method == "PATCH":

            data = request.get_json()


            if "name" in data:
                user.name =  data["name"]

            if "email" in data:
                if not valid_email(data["email"]):
                    return jsonify({"error": "A valid email is required"}), 400
                user.email_encrypted = encrypt_email(data["email"])
                user.email_lookup = email_lookup(data["email"])

            if not save_user():
                return jsonify({"error": "email already exists"}), 409

            return jsonify(user.to_dict()), 200

    #get
        elif request.method == "GET":
            return jsonify(user.to_dict()), 200

    #delete
        elif request.method == "DELETE":
            # sqlite can give this id to a new user later, and that user must
            # not get the old token
            db.session.execute(db.delete(UserIntegration).where(UserIntegration.user_id == uid))
            db.session.delete(user)
            db.session.commit()
            return jsonify({"deleted": uid}), 200
            
    else:
        return f"User not found with this id: {user_id}", 404



# the label for AES-GCM, a locked token opens only for the same user
def github_label(user_id):
    return f"user:{user_id}:github"


def valid_github_token(token):
    return isinstance(token, str) and re.fullmatch(r"(ghp_|github_pat_)[A-Za-z0-9_]{16,}", token) is not None


def find_github(user_id):
    return db.session.scalar(
        db.select(UserIntegration).where(
            UserIntegration.user_id == user_id,
            UserIntegration.provider == "github",
        )
    )


# save a github token for a user, or replace the old one
@bp.route("/users/<int:user_id>/integrations/github", methods=["PUT"])
@require_api_key
def save_github(user_id):
    if db.session.get(User, user_id) is None:
        return jsonify({"error": "user not found"}), 404

    data = request.get_json()
    token = data.get("token") if isinstance(data, dict) else None
    if not valid_github_token(token):
        return jsonify({"error": "A valid github token is required"}), 400

    integration = find_github(user_id)
    if integration is None:
        integration = UserIntegration(user_id=user_id, provider="github")
        db.session.add(integration)
    integration.token_encrypted = encrypt_token(token, github_label(user_id))
    integration.last4 = token[-4:]
    db.session.commit()

    return jsonify(integration.to_dict()), 200


# shows only the last 4 characters of the token
@bp.route("/users/<int:user_id>/integrations/github", methods=["GET"])
@require_api_key
def show_github(user_id):
    integration = find_github(user_id)
    if integration is None:
        return jsonify({"error": "no github token saved for this user"}), 404
    return jsonify(integration.to_dict()), 200


# the repos of a user, with the token they saved
@bp.route("/users/<int:user_id>/github/repos", methods=["GET"])
@require_api_key
def user_github_repos(user_id):
    integration = find_github(user_id)
    if integration is None:
        return jsonify({"error": "no github token saved for this user"}), 404

    try:
        token = decrypt_token(integration.token_encrypted, github_label(user_id))
    except InvalidTag:
        # never log the token, only whose it is
        app.logger.error("could not read the github token of user %s", user_id)
        return jsonify({"error": "could not read stored token"}), 500

    try:
        response = requests.get(
            "https://api.github.com/user/repos",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
            },
            params={"per_page": 100},
            timeout=10,
        )
    except requests.RequestException:
        return jsonify({"error": "Could not reach GitHub"}), 502

    if response.status_code == 401:
        return jsonify({"error": "GitHub did not accept the token"}), 502
    if response.status_code != 200:
        return jsonify({"error": "GitHub API request failed"}), 502

    return jsonify([
        {"name": repo["name"], "url": repo["html_url"]}
        for repo in response.json()
    ])


#here we make an endpitn  that counts the visits
@bp.route("/visits", methods=["GET", "POST"])
def visits():
    visit_count = db.session.scalar(
        db.select(Visits).order_by(Visits.id).limit(1)
    )
    is_new = visit_count is None

    if is_new:
        visit_count = Visits(num_of_visitors=0)
        db.session.add(visit_count)

    if request.method == "POST":
        visit_count.num_of_visitors += 1

    if is_new or request.method == "POST":
        db.session.commit()

    return jsonify(visit_count.to_dict()), 200



# shows which ip flask thinks the visitor has
@bp.route("/whoami", methods=["GET"])
def whoami():
    return jsonify({"remote_addr": request.remote_addr}), 200


# get public repos with a specified username

@bp.route("/github/repos/<username>", methods=["GET"])
def github_repos(username):
    try:
        response = requests.get(
            f"https://api.github.com/users/{username}/repos",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {app.config['GITHUB_TOKEN']}",
            },
            params={"per_page": 100},
            timeout=10,
        )
    except requests.RequestException:
        return jsonify({"error": "Could not reach GitHub"}), 502

    if response.status_code == 404:
        return jsonify({"error": "GitHub user not found"}), 404

    if response.status_code != 200:
        return jsonify({"error": "GitHub API request failed"}), 502

    repos = response.json()
    return jsonify([
        {"name": repo["name"], "url": repo["html_url"]}
        for repo in repos
    ])



# try to create an issue to a public repo, i should get a method not allowed error
@bp.route("/repos/Manolis8/<repo>/issues", methods=["POST"])
def github_issues(repo):
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object with a title"}), 400

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Issue title is required"}), 400

    issue_data = {"title": title.strip()}
    body = data.get("body")
    if body is not None:
        if not isinstance(body, str):
            return jsonify({"error": "Issue body must be text"}), 400
        issue_data["body"] = body

    try:
        response = requests.post(
            f"https://api.github.com/repos/Manolis8/{repo}/issues",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {app.config['GITHUB_TOKEN']}",
            },
            json=issue_data,
            timeout=10,
        )
    except requests.RequestException:
        return jsonify({"error": "Could not reach GitHub"}), 502

    if response.status_code != 201:
        return jsonify(response.json()), response.status_code

    return jsonify(response.json()), 201




# GET with query 
@bp.route("/users", methods=["GET"])
def usersbyname():
    name = request.args.get("name")

    if not name:
        names = db.session.scalars(db.select(users.c.name)).all()
        return names
    
    return "Code red"


#POST
@bp.route("/users", methods=["POST"])
def add_user():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object with a name and an email"}), 400

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "You didnt give a name to the user"}), 400

    email = data.get("email")
    if not valid_email(email):
        return jsonify({"error": "A valid email is required"}), 400

    # the database only gets the encrypted email and its lookup hash
    user = User(
        name=name.strip(),
        email_encrypted=encrypt_email(email),
        email_lookup=email_lookup(email),
    )
    db.session.add(user)
    if not save_user():
        return jsonify({"error": "email already exists"}), 409

    return jsonify(user.to_dict()), 201


app.register_blueprint(bp)


# return json instead of flask's default html error pages
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "not found"}), 404


@app.errorhandler(405)
def bad_method(e):
    return jsonify({"error": "method not allowed"}), 405


if __name__ == "__main__":
    #run debug == true if you are not in prod
    app.run(debug=True)