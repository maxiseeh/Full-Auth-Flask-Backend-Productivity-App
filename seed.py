from faker import Faker
from app import app, db
from models import User, Note

fake = Faker()

categories = ["work", "personal", "ideas", "general"]

with app.app_context():
    # clear old data before seeding
    Note.query.delete()
    User.query.delete()
    db.session.commit()

    for i in range(3):
        user = User(
            username=fake.unique.user_name(),
            email=fake.unique.email(),
        )
        user.set_password("password123")
        db.session.add(user)
        db.session.flush()

        for j in range(5):
            note = Note(
                title=fake.sentence(nb_words=4).rstrip("."),
                content=fake.paragraph(nb_sentences=3),
                category=fake.random_element(categories),
                user_id=user.id,
            )
            db.session.add(note)

    db.session.commit()
    print("Seeded 3 users with 5 notes each!")
