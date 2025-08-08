from flask_migrate import Migrate
from app import create_app, db

app = create_app()
migrate = Migrate(app, db)

if __name__ == '__main__':
    with app.app_context():
        if not db.engine.has_table('users'):
            db.create_all()
            print("Tables created successfully!")
