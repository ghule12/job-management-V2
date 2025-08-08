from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    first_name = db.Column(db.String(64))
    last_name = db.Column(db.String(64))
    phone = db.Column(db.String(20))
    employee_id = db.Column(db.String(20), unique=True)
    contact_address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_admin = db.Column(db.Boolean, default=False)
    role = db.Column(db.String(20), default='user')
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    def can_access_job(self, job):
        if self.role == 'admin':
            return True
        return job.team_id == self.team_id

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    users = db.relationship('User', backref='team', lazy='dynamic')
    jobs = db.relationship('Job', backref='team', lazy='dynamic')
    
    @property
    def total_members(self):
        return self.users.count()
    
    @property
    def active_jobs(self):
        return self.jobs.filter_by(status='in_progress').count()
    
    @property
    def completion_rate(self):
        total_jobs = self.jobs.count()
        if total_jobs == 0:
            return 0
        completed_jobs = self.jobs.filter_by(status='completed').count()
        return (completed_jobs / total_jobs) * 100
    
    @property
    def average_job_hours(self):
        jobs = self.jobs.all()
        if not jobs:
            return 0
        total_hours = sum(job.completed_hours for job in jobs)
        return total_hours / len(jobs)
    
    def get_hours_by_period(self, period='weekly'):
        from sqlalchemy import func
        if period == 'daily':
            group_by = func.date(HourAllocation.date)
        elif period == 'weekly':
            group_by = func.date_trunc('week', HourAllocation.date)
        else:  # monthly
            group_by = func.date_trunc('month', HourAllocation.date)
            
        return db.session.query(
            group_by.label('period'),
            func.sum(HourAllocation.completed_hours).label('hours')
        ).join(Job).filter(Job.team_id == self.id).group_by('period').all()

    def __repr__(self):
        return f'<Team {self.name}>'

class Job(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='open')
    priority = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    deadline = db.Column(db.DateTime)
    total_hours = db.Column(db.Float, default=0.0)
    completed_hours = db.Column(db.Float, default=0.0)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))
    start_date = db.Column(db.DateTime)
    is_overdue = db.Column(db.Boolean, default=False)
    completion_rate = db.Column(db.Float, default=0.0)
    allocations = db.relationship('HourAllocation', backref='job', lazy='dynamic')
    creator = db.relationship('User', foreign_keys=[created_by], backref='created_jobs')
    
    @property
    def hours_remaining(self):
        return max(0, self.total_hours - self.completed_hours)
    
    @property
    def days_until_deadline(self):
        if not self.deadline:
            return None
        return (self.deadline - datetime.utcnow()).days
    
    @property
    def is_approaching_deadline(self):
        if not self.deadline:
            return False
        days_remaining = self.days_until_deadline
        return days_remaining is not None and 0 < days_remaining <= 7  # 7 days threshold

    def __repr__(self):
        return f'<Job {self.title}>'

class HourAllocation(db.Model):
    __tablename__ = 'hour_allocations'
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    allocated_hours = db.Column(db.Float, nullable=False)
    completed_hours = db.Column(db.Float, default=0.0)
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    notes = db.Column(db.Text)
    approval_date = db.Column(db.DateTime)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    approver = db.relationship('User', foreign_keys=[approved_by], backref='approved_allocations')
    user = db.relationship('User', foreign_keys=[user_id], backref='hour_allocations')

    def __repr__(self):
        return f'<HourAllocation {self.job_id} - {self.user_id}>'
