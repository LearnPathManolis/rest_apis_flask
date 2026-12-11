Learn Basic things in rest apis from this video:

[tutorial](https://www.youtube.com/watch?v=LzOtbUw6f_o)

basic rest api exercise in python and flask:
[python_tutorial](https://www.youtube.com/watch?v=GMppyAPbLYk)


exercises:
Proper GET: return jsonify(user_data) instead of an f-string. If the user doesn't exist, return {"error": "not found"} with a 404. Right now you get a 200 that says None.
List all: add GET /users, which returns every user.
Validate input: in POST, if name or email is missing, return a 400 with an error message. 
Query filter: GET /users?name=Elena returns only the matches. Use request.args.get("name").
Update: PATCH /users/<user_id> changes only the fields you send, for example just the email. Return 200, or 404 if the user doesn't exist.
Delete: DELETE /users/<user_id> returns "" with a 204, or a 404.
Make it RESTful: rename the routes to /users and /users/<user_id>. One path should handle several methods, for example @app.route("/users", methods=["GET", "POST"]) with an if request.method == "POST": inside.