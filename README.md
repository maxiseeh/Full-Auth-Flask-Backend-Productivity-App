# Flask Notes API

A simple notes app backend built with Flask. Users can sign up, log in, and manage their own notes. All note routes are protected with JWT — you can only see and edit your own notes.

---

## Installation

```bash
pipenv install
pipenv shell
flask db init
flask db migrate -m "initial migration"
flask db upgrade
python seed.py
```

---

## Running

```bash
flask run
```

App runs at `http://127.0.0.1:5000`

---

## Endpoints

| Method | Endpoint         | Description                        | Auth |
|--------|------------------|------------------------------------|------|
| POST   | `/signup`        | Register a new user, returns JWT   | No   |
| POST   | `/login`         | Log in, returns JWT                | No   |
| GET    | `/me`            | Get current logged in user         | Yes  |
| GET    | `/notes`         | Get all your notes (paginated)     | Yes  |
| POST   | `/notes`         | Create a new note                  | Yes  |
| GET    | `/notes/<id>`    | Get one note by ID                 | Yes  |
| PATCH  | `/notes/<id>`    | Update a note                      | Yes  |
| DELETE | `/notes/<id>`    | Delete a note                      | Yes  |

Pagination params for `GET /notes`: `page` (default 1), `per_page` (default 10)

---

## Tech Stack

Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-RESTful, Flask-Bcrypt, Flask-JWT-Extended, Marshmallow, Faker
