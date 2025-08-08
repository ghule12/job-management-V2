import os
os.environ['FLASK_APP'] = 'application.py'

from application import app, db

with app.app_context():
    # Add is_active column if it doesn't exist
    from sqlalchemy import text
    try:
        db.session.execute(text('ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE'))
        db.session.commit()
        print("Added is_active column to users table")
    except Exception as e:
        print(f"Error adding column: {e}")
        db.session.rollback()
