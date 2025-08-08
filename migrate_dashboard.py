import os
os.environ['FLASK_APP'] = 'application.py'

from application import app, db
from sqlalchemy import text

with app.app_context():
    # Add new columns to jobs table
    db.session.execute(text('''
        ALTER TABLE jobs 
        ADD COLUMN IF NOT EXISTS completed_hours FLOAT DEFAULT 0.0,
        ADD COLUMN IF NOT EXISTS start_date TIMESTAMP,
        ADD COLUMN IF NOT EXISTS is_overdue BOOLEAN DEFAULT FALSE,
        ADD COLUMN IF NOT EXISTS completion_rate FLOAT DEFAULT 0.0
    '''))
    
    # Add new columns to hour_allocations table
    db.session.execute(text('''
        ALTER TABLE hour_allocations 
        ADD COLUMN IF NOT EXISTS completed_hours FLOAT DEFAULT 0.0,
        ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'pending',
        ADD COLUMN IF NOT EXISTS notes TEXT,
        ADD COLUMN IF NOT EXISTS approval_date TIMESTAMP,
        ADD COLUMN IF NOT EXISTS approved_by INTEGER REFERENCES users(id)
    '''))
    
    db.session.commit()
    print("Added new columns for enhanced dashboard functionality")
