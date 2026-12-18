from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from database import db, User, users

app = Flask(__name__)

# connect flask to sqlite and bind db to THIS app
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///user.db"
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


#anything inside <> will be abel to retrieved and put isndie a method 
# as input

@app.route("/users/<user_id>", methods=["PATCH","GET", "DELETE"])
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
                user.email = data["email"]

            db.session.commit()


            return jsonify(user.to_dict()), 200

    #get
        elif request.method == "GET":
            return jsonify(user.to_dict()), 200

    #delete
        elif request.method == "DELETE":
            db.session.delete(user)
            db.session.commit()
            return jsonify({"deleted": uid}), 200
            
    else:
        return f"User not found with this id: {user_id}", 404



# GET with query 
@app.route("/users", methods=["GET"])
def usersbyname():
    name = request.args.get("name")

    if not name:
        names = db.session.scalars(db.select(users.c.name)).all()
        return names
    
    return "Code red"


#POST
@app.route("/create-user", methods=["POST"])
def add_user():
    data = request.get_json()

    if not data or not data.get("name"):
        return "You didnt give a name to the user", 400

    #add thsoe details to the databse
    user = User(
        name=data["name"],
        email=data["email"]
    )

    db.session.add(user)
    db.session.commit()

    return jsonify(data), 201

if __name__ == "__main__":
    #run debug == true if you are not in prod
    app.run(debug=True)