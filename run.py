from app import create_app, db, migrate
from app.models import User

app = create_app()
migrate.init_app(app, db)

if __name__ == '__main__':
    with app.app_context():
        # Create default admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")
    
    app.run(debug=True)
