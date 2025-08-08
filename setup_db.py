from application import app, db
from models import User

with app.app_context():
    # Drop all tables
    try:
        # Drop all tables using raw SQL to handle dependencies
        db.session.execute(db.text('DROP TABLE IF EXISTS hour_allocations CASCADE'))
        db.session.execute(db.text('DROP TABLE IF EXISTS jobs CASCADE'))
        db.session.execute(db.text('DROP TABLE IF EXISTS users CASCADE'))
        db.session.execute(db.text('DROP TABLE IF EXISTS teams CASCADE'))
        db.session.commit()
        print("Dropped all tables")
    except Exception as e:
        print(f"Error dropping tables: {e}")
        db.session.rollback()
    
    # Create all tables
    db.create_all()
    print("Created all tables")
    
    # Create admin user
    admin = User(
        username='admin',
        email='admin@example.com',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print("Created admin user: admin/admin123")
