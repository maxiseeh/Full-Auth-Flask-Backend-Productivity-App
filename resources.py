from flask import request
from flask_restful import Resource
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app import db
from models import User, Note, user_schema, note_schema, notes_schema


class SignUp(Resource):
    def post(self):
        data = request.get_json()

        # validate the incoming data
        try:
            validated = user_schema.load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        # make sure username and email aren't already taken
        if User.query.filter_by(username=validated["username"]).first():
            return {"error": "Username already taken"}, 409
        if User.query.filter_by(email=validated["email"]).first():
            return {"error": "Email already registered"}, 409

        user = User(username=validated["username"], email=validated["email"])
        user.set_password(validated["password"])
        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return {"token": token, "user": user_schema.dump(user)}, 201


class Login(Resource):
    def post(self):
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")

        user = User.query.filter_by(username=username).first()

        # check user exists and password is correct
        if not user or not user.check_password(password):
            return {"error": "Invalid credentials"}, 401

        token = create_access_token(identity=str(user.id))
        return {"token": token, "user": user_schema.dump(user)}, 200


class Me(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        user = db.session.get(User, user_id)
        if not user:
            return {"error": "User not found"}, 404
        return user_schema.dump(user), 200


class NoteList(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())

        # get page and per_page from query params, default to 1 and 10
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        pagination = Note.query.filter_by(user_id=user_id).order_by(Note.updated_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

        return {
            "notes": notes_schema.dump(pagination.items),
            "total": pagination.total,
            "pages": pagination.pages,
            "page": pagination.page,
        }, 200

    @jwt_required()
    def post(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()

        try:
            validated = note_schema.load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        note = Note(**validated, user_id=user_id)
        db.session.add(note)
        db.session.commit()
        return note_schema.dump(note), 201


class NoteDetail(Resource):
    @jwt_required()
    def get(self, note_id):
        user_id = int(get_jwt_identity())
        note = db.session.get(Note, note_id)

        if not note:
            return {"error": "Note not found"}, 404
        # make sure the note belongs to the logged in user
        if note.user_id != user_id:
            return {"error": "Forbidden"}, 403

        return note_schema.dump(note), 200

    @jwt_required()
    def patch(self, note_id):
        user_id = int(get_jwt_identity())
        note = db.session.get(Note, note_id)

        if not note:
            return {"error": "Note not found"}, 404
        if note.user_id != user_id:
            return {"error": "Forbidden"}, 403

        data = request.get_json()
        try:
            validated = note_schema.load(data, partial=True)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        for key, value in validated.items():
            setattr(note, key, value)

        db.session.commit()
        return note_schema.dump(note), 200

    @jwt_required()
    def delete(self, note_id):
        user_id = int(get_jwt_identity())
        note = db.session.get(Note, note_id)

        if not note:
            return {"error": "Note not found"}, 404
        if note.user_id != user_id:
            return {"error": "Forbidden"}, 403

        db.session.delete(note)
        db.session.commit()
        return {}, 204


def register_routes(api):
    api.add_resource(SignUp, "/signup")
    api.add_resource(Login, "/login")
    api.add_resource(Me, "/me")
    api.add_resource(NoteList, "/notes")
    api.add_resource(NoteDetail, "/notes/<int:note_id>")
