from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return "Hello!!!!"


users_data = {
            "usr_849201": {
                "name": "Elena Rostova",
                "email": "elena.rostova@example.com"
            },
            "usr_391048": {
                "name": "Marcus Vance",
                "email": "m.vance92@example.com"
            },
            "usr_772914": {
                "name": "Priya Patel",
                "email": "priya.patel@example.com"
            },
            "usr_105832": {
                "name": "Liam O'Connor",
                "email": "liam.oconnor@example.com"
            },
            "usr_629475": {
                "name": "Chloe Chen",
                "email": "chloe.chen@example.com"
            }
    }



#anything inside <> will be abel to retrieved and put isndie a method 
# as input

@app.route("/users/<user_id>", methods=["PATCH","GET"])
def edit_and_see_users(user_id):

    if user_id in users_data:

    #patch
        if request.method == "PATCH":

            data = request.get_json()


            if "name" in data:
                users_data[user_id]["name"] = data["name"]

            if "email" in data:
                users_data[user_id]["email"] = data["email"]


            return jsonify(users_data), 200

    #get
        elif request.method == "GET":
            user_data = users_data.get(user_id)

            return f"{user_data}"

    #delete
        elif request.method == "DELETE":
            users_data.pop(user_id)
            return jsonify(users_data), 201
            
    else:
        return f"User not found with thsi id: {user_id}"



# GET with query 
@app.route("/users", methods=["GET"])
def usersbyname():
    name = request.args.get("name")

    if not name:
        return jsonify(users_data), 201

    matches = {}


  # loop through each user ID and their info

  # remeber itesm give the key-value pairs, so uid is the key and the value is the 
  # info like name and email
    for uid, info in users_data.items():
        user_name = info["name"].lower()
        search_term = name.lower()

        # check if the search term is inside the user's name
        if search_term in user_name:
            matches[uid] = info

    return jsonify(matches), 200


#POST
@app.route("/create-user", methods=["POST"])
def add_user():

    data = request.get_json()
    users_data.update(data)

    if data.get("name") == "" or data.get("name") is None:
        return "You didnt give a name to the user", 400
    else:
        return jsonify(data), 201


if __name__ == "__main__":
    #run debug == true if you are not in prod
    app.run(debug=True)